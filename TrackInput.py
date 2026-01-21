import os
import random
import subprocess
import time
from abc import ABC, abstractmethod
import docx
import docx.opc.exceptions
import pandas
import re
import ConfigData
import plistlib

cd = ConfigData


class TrackModel:
    """
    Model representing a track.
    Constructor Arguments:
    Name - str: the name of the track
    artist - str: the track artist
    album - str: track album
    Non-Constructor members:
    track_id from Spotify
    """

    def __init__(self, name, album, artist):
        self.name = name
        self.album = album
        self.artist = artist
        self.track_id = ""

    def __repr__(self):
        return f'<{self.name}, {self.album},{self.artist} {self.track_id}>'

    def __str__(self):
        return f'<{self.name}, {self.album},{self.artist} {self.track_id}>'


class InputFileNotRecognized(Exception):
    """Exception raised when input file type can't be parsed """

    def __init__(self, message):
        self.message = message
        super().__init__(self.message)


class IngestorInterface(ABC):
    """
    An abstract base class that provides the pattern for various
    ingestor classes - each responsible for consuming data that is
    presented in a unique format.
    """
    allowed_extensions = []

    """
    Class method that is used to match the ingestor subclass to the file
    being parsed.   
    Arguments:
    path - str path to file being parsed.
    returns a boolean indicating if the file extension matches the allowed
    extension for an ingestor subclass.
    """

    @classmethod
    def can_ingest(cls, path: str):
        ext = path.split('.')[-1]
        return ext in cls.allowed_extensions

    """
    A method that is overwritten by each ingestor subclass. The subclass
    implementations provide the details of how to parse the particular
    file type. 
    Arguments: 
    path - str path to file being parsed.
    """

    @classmethod
    @abstractmethod
    def parse(cls, path: str):
        pass


class DocxIngestor(IngestorInterface):
    """
    An implementation of an ingestor subclass that can parse a docx file.
    """

    allowed_extensions = ['docx']

    """
    A class method designed to parse docx files.
    Arguments: 
    path - str path to file being parsed.
    returns: a list containing track objects found in this document.
    """

    @classmethod
    def parse(cls, path: str):
        if not cls.can_ingest(path):
            raise Exception('Cannot ingest exception')
        doc_tracks = []
        try:
            doc = docx.Document(path)
        except docx.opc.exceptions.PackageNotFoundError:
            print(f'{path} not found... Skipping')
            return doc_tracks

        # read the document as paragraphs. track, album and artist are
        # comma delimited. For each track found, create a new track
        # object, call the constructor append the new  track object to a list.
        for para in doc.paragraphs:
            if para.text != "":
                parsed = para.text.split(',')
                new_tracks = TrackModel(parsed[0], parsed[1], parsed[2])
                doc_tracks.append(new_tracks)
        return doc_tracks


class TextIngestor(IngestorInterface):
    """
    An implementation of an ingestor subclass that can parse a text file.
    """
    allowed_extensions = ['txt']

    """
        A class method designed to parse text files.
        Arguments: 
        path - str path to file being parsed.
        returns: a list containing track objects found in this document.
    """

    @classmethod
    def parse(cls, path: str):
        if not cls.can_ingest(path):
            raise Exception('Cannot ingest exception')
        return TextReader(path)


class PLISTIngestor(IngestorInterface):
    """
        An implementation of an ingestor subclass that can parse a plist XML file.
        """
    allowed_extensions = ['xml']

    """
    A class method designed to parse xml files in plist format, which is the
    typical ios output for iTunes.
    Arguments: 
    path - str path to file being parsed.
    returns: a list containing track objects found in this document.
    """

    @classmethod
    def parse(cls, path: str):
        if not cls.can_ingest(path):
            raise Exception('Cannot ingest exception')
        doc_tracks = []
        try:
            with open(path, "rb") as fil:
                plist = plistlib.load(fil)
            tracks = plist["Tracks"]
        except FileNotFoundError:
            print(f'{path} not found... Skipping')
            return doc_tracks

        # For each track found, create a new track object, call the
        # constructor and append the new  track object to a list.
        # must have artist and name,
        album = " "
        name = " "
        artist = " "
        for key, value in tracks.items():
            try:
                artist = value["Artist"]
                name: value["Name"]
                album = value["Album"]
            except KeyError:
                print("key error - name or artist not found")
            # name, album, artist
            new_tracks = TrackModel(name, album, artist)
            doc_tracks.append(new_tracks)
        return doc_tracks


def TextReader(fil):
    """
    A utility class used by Text Ingestor
    :param fil: a text file
    :return: a list of track objects
    """
    tracks = []
    # read each line in the text file. Assumes comma delimited
    # track data. For each track found, create a new track object and append to
    # a list.
    with open(fil, 'r') as file_ref:
        for line in file_ref.readlines():
            line = line.strip('\n\r').strip()
            if len(line) > 0:
                parsed = line.split(',')
                new_track = TrackModel(parsed[0], parsed[1], parsed[2])
                tracks.append(new_track)
    return tracks


class PDFIngestor(IngestorInterface):
    """
        An implementation of an ingestor subclass that can parse a PDF file.
        expected format as exported from iTunes:
        Index     Name     Time     Album     Artist
    """
    allowed_extensions = ['pdf']

    """
        A class method designed to convert PDF to text files which can then
        be parsed. A random name is created for the temporary text file.
        Once the resultant text file is parsed, the text file is deleted.
        Arguments: 
        path - str path to file being parsed.
        returns: a list containing objects found in this document.
    """

    @classmethod
    def parse(cls, path: str):
        if not cls.can_ingest(path):
            raise Exception('Cannot ingest exception')
        tmp = f'./tmp/{random.randint(0, 100000)}.txt'

        subprocess.call(['pdftotext', '-table', path, tmp])
        q_list = []
        # read each line in the text file. Assumes comma delimited
        # track data. For each track found, create a new track object and
        # append to a list.
        with open(tmp, 'r') as file_ref:
            for line in file_ref.readlines():
                line = line.strip('\n\r').strip()

                # remove multiple spaces between columns and replace
                # with one comma
                line = re.sub(r'\s{2,}', ',', line)
                line = re.sub(r'\s+', ' ', line)

                # skip lines that don't start with an integer
                # (an artifact of PDF export from iTunes)
                first_char = line[:1]
                is_int = True
                try:
                    int(first_char)
                except ValueError:
                    is_int = False

                # exclude any line with the string 'hours' in it
                # (an artifact of PDF export from iTunes)
                hours_inc = 'hours' in line

                if len(line) > 0 and is_int and hours_inc is False:
                    parsed = line.split(',')
                    try:
                        new_track = TrackModel(parsed[1], parsed[3], parsed[4])
                        q_list.append(new_track)
                    except IndexError:
                        print("Data not found, Skipping: " + line)

        # clean up the text file that was created as part of PDF parsing.
        # the attempt to remove the file may fail initially since it may
        # not be fully closed when os.remove is called. If this is the case,
        # sleep a short amount of time and try again.
        try:
            os.remove(tmp)
        except OSError:
            time.sleep(1)
            os.remove(tmp)
        return q_list


class CSVIngestor(IngestorInterface):
    """
       An implementation of an ingestor subclass that can parse a CSV file.
    """
    allowed_extensions = ['csv']

    """
    A class method designed to parse CSV files.
    Arguments: 
    path - str path to file being parsed.
    returns: a list containing track objects found in this document.
    """

    @classmethod
    def parse(cls, path: str):
        if not cls.can_ingest(path):
            raise Exception('Cannot ingest exception')
        csv_tracks = []
        try:
            df = pandas.read_csv(path, header=0)
            for index, row in df.iterrows():
                new_tracks = TrackModel(row['Name'], row['Album'],
                                        row['Artist'])
                csv_tracks.append(new_tracks)
        except FileNotFoundError:
            print(f'{path} not found... Skipping')
        return csv_tracks


class Ingestor(IngestorInterface):
    """
    An implementation of an ingestor subclass that is used to identify the
    correct ingestor to use for the file in question.
    """

    """
    A class method designed to iterate through the ingestor subclasses and
    identify the proper one by calling the 'can_ingest' method for each 
    Ingestor.

    Arguments: 
    path - str path to file being parsed.
    returns: the parse method for the proper ingestor.
    """

    @classmethod
    def parse(cls, path: str):
        importers = [DocxIngestor, CSVIngestor, PDFIngestor, TextIngestor,
                     PLISTIngestor]
        for importer in importers:
            if importer.can_ingest(path):
                return importer.parse(path)
        raise InputFileNotRecognized(f'No suitable ingestor found for {path}')


def init(infile):
    tracks = []
    tracks.extend(Ingestor.parse(infile))
    return tracks
