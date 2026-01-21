About: 
A small project (just for fun) that allows the user to create a new Spotify playlist and import tracks from a few different file formats into that playlist. 
IMPORTANT: this application should not be installed on a shared computer. Client credentials/secrets are written to disk in clear text. 

Installing the Program:  
1. create an App as shown here: https://developer.spotify.com/documentation/web-api/tutorials/getting-started#create-an-app. The redirect URI should be http://127.0.0.1:XXXX/callback.
2. After creating the app in Spotify dashboard, copy these items to the config_data.json file to the config folder, leaving the other entries in the file as is. The config folder must have the same root as the python application. 
"CALLBACK": "XXXXXXX",
"CLIENT_ID": "XXXXXXX",
"CLIENT_SECRET": "XXXXXXX"
3. create a python venv and install the following libraries: 
   pandas
   python-docx
   requests
4. Get an authorization code: open a shell, navigate to where the python scripts are installed and run: python3 SpotifyAuthCode.py. The user may be required to log into their spotify account, and a new browser tab will be opened at the callback address: 127.0.0.1:XXXX/callback. From the URL, copy all the characters between "code=" and "&state=" to the config_data.json file under the name/value pair: "AUTH_CODE": "XXXXX". You should not have to run SpotifyAuthCode.py again unless the Spotify user has changed.
5. Your configuration file should now look like this: 

{
    "ACCESS_TOKEN": "", <-- will be populated by the python application
    "REFRESH_TOKEN": "", <-- will be populated by the python application
    "AUTH_CODE": "XXXXX", <-- copied from your web browser as a result of running SpotifyAuthCode.py
    "CALLBACK": "http://127.0.0.1:XXXX/callback", <-- from the application created in Spotify Dashboard
    "CLIENT_ID": "XXXXX", <-- from the application created in Spotify Dashboard
    "CLIENT_SECRET": "XXXXX", <-- from the application created in Spotify Dashboard
    "SCOPE": "user-library-read playlist-modify-private playlist-modify-public user-read-private user-read-email",
    "UID": ""  <-- will be populated by the python application
} 
6. Create a file with the list of tracks to add to your new playlist. The format can be txt, docx, comma delimited (csv) or PDF. See examples in folder named "Data"
csv: column headers in first row Name, Album, Artist
docx: comma delimited Name, Album, Artist (no header row needed, no tables)
PDF: index, name, time, album, artist (as outputted from iTunes). Note that PDF parsing is specfic to how iTunes formats file output.
txt: comma delimited Name, Album, Artist

Running the program: 
1 - from the command line, navigate to where the python application is installed.
2 - The application has a command line interface: python3 SpotifyConnect.py --playlist_name "your playlist name" --input_file "path to your input file"

Resources used: 
https://stackoverflow.com/questions/64461018/using-python-to-get-a-track-from-the-spotify-api-by-using-search-endpoint
https://python.plainenglish.io/bored-of-libraries-heres-how-to-connect-to-the-spotify-api-using-pure-python-bd31e9e3d88a
https://developer.spotify.com/documentation/web-api


