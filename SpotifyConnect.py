import requests
import base64
import json
import ConfigData
import TrackInput
import argparse

configuration_data = ConfigData
configuration_data.load_config()
CLIENT_ID = configuration_data.get_client_id()
CALLBACK = configuration_data.get_callback()
AUTH_CODE = configuration_data.get_authcode()
CLIENT_SECRET = configuration_data.get_client_secret()
USER_ID = configuration_data.get_user_id()
track_input = TrackInput


def createPlaylist(tkn, uid, pl_name):
    """
        A method used to create a playlist for the authenticated user
         - Access Token
         - Spotify user id
         :returns: the Spotify id of the created playlist
    """
    pl_headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {tkn}"
    }

    PLAYLIST_URL = f'https://api.spotify.com/v1/users/{uid}/playlists'
    pl_data = {
        "name": pl_name,
        "description": f"my playlist {pl_name}",
        "public": False
    }

    # change python dict to json
    pl_data_json = json.dumps(pl_data)

    playlist_response = requests.post(PLAYLIST_URL, data=pl_data_json,
                                      headers=pl_headers)
    if playlist_response.status_code == 201:
        print(f"Playlist {pl_name} successfully created")
        return playlist_response.json()['id']
    else:
        print(f"Playlist creation error: {playlist_response.reason}")
        return None


def getUserID(uid_access):
    """
            A method used to get the user ID for the authenticated Spotify user
            :param: authentication token
            :returns: the user profile for the Spotify user authenticated
    """
    uid_headers = {'Authorization': 'Bearer {token}'.format(token=uid_access)}
    uid_response = requests.get('https://api.spotify.com/v1/me',
                                headers=uid_headers)
    if uid_response.status_code == 200:
        print("User ID Successfully Retrieved")
        return uid_response.json()
    else:
        print(f"user ID not retrieved. {uid_response.reason}")
        return None


def refreshToken(refresh_token):
    """
         A method used to utilize the refresh token API (and update expired
         tokens)
         :param: refresh token
         :returns: authentication and refresh tokens
    """
    encoded_credentials = base64.b64encode(
        CLIENT_ID.encode() + b':' + CLIENT_SECRET.encode()).decode("utf-8")
    token_headers = {
        "Authorization": "Basic " + encoded_credentials,
        "Content-Type": "application/x-www-form-urlencoded"
    }

    token_data = {
        "grant_type": "refresh_token",
        "refresh_token": refresh_token
    }

    ret = requests.post("https://accounts.spotify.com/api/token",
                        data=token_data, headers=token_headers)

    if ret.status_code == 200:
        print("Token Refresh Successful")
        return ret.json()
    else:
        print(f"Token Refresh not Successful {ret.reason}")
        return None


def getTokenForAuth():
    """
             A method used to utilize the Spotify API to retrieve an
             authentication token
             :returns: authentication and refresh tokens
    """
    encoded_credentials = base64.b64encode(
        CLIENT_ID.encode() + b':' + CLIENT_SECRET.encode()).decode("utf-8")

    token_headers = {
        "Authorization": "Basic " + encoded_credentials,
        "Content-Type": "application/x-www-form-urlencoded"
    }

    token_data = {
        "grant_type": "authorization_code",
        "code": AUTH_CODE,
        "redirect_uri": CALLBACK
    }

    ret = requests.post("https://accounts.spotify.com/api/token",
                        data=token_data, headers=token_headers)

    if ret.status_code == 200:
        print("Token grant Successful")
        return ret.json()
    else:
        print(f"Token grant not Successful {ret.reason}")
        return None


def add_track_to_playlist(pl_id, uris, tkn):
    """
       A method used to add a track to a user playlist
       :param: spotify playlist id, track unique identifier, Access token
       :returns: Snapshot ID for the playlist
    """
    track_to_add = f"spotify:track:{uris}"
    pl_data = {'uris': [track_to_add]}
    pl_headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {tkn}"
    }
    ADD_PLAYLIST_URL = f'https://api.spotify.com/v1/playlists/{pl_id}/tracks'
    # change python dict to json
    pl_data_json = json.dumps(pl_data)
    ret = (requests.post(ADD_PLAYLIST_URL,
                         data=pl_data_json, headers=pl_headers))
    if ret.status_code == 201:
        print(f"Track {uris} successfully added")

    else:
        print(f"Track addition of {uris} not Successful {ret.reason}")


def getTrackID(artist, track, album, hdrs):
    """
    A method to query spotify and retrieve a track ID for each track on the
    input list. Note that the album name is part of the method call, but is
    currently not used on the API call. first try with album. If album not
    found, then try again without album. If this still fails, return None.
    :param artist: track artist
    :param track: track name
    :param album: track album
    :param hdrs: headers needed for API Call
    :return: the track ID, if found
    """
    BASE_URL = 'https://api.spotify.com/v1/'
    # try to find track using album, artist and name
    res = requests.get(
        f'{BASE_URL}search?q=artist:{artist}%20track:{track}%20album:{album}&type=track'
        f'&limit=1&market=ES', headers=hdrs)
    res = res.json()
    try:
        print(f"{artist},{track},{album},{res['tracks']['items'][0]['id']} "
              f"Found")
        return res['tracks']['items'][0]['id']
    except IndexError:
        print(f"{artist},{track},{album} not found - trying without album")
        # try without album
        res = requests.get(
            f'{BASE_URL}search?q=artist:{artist}%20track:{track}&type=track'
            f'&limit=1&market=ES', headers=hdrs)
        res = res.json()
        try:
            print(
                f"{artist},{track},{res['tracks']['items'][0]['id']} "
                f"Found - adding without album")
            return res['tracks']['items'][0]['id']
        except IndexError:
            print(f"{artist},{track},{album} not found- can't add")
            return None


def get_token_for_query():
    """
    A method used to get a general query token. Note that this token is
    different tokens required to access user related information.
    :return: a header including the access token
    """
    AUTH_URL = "https://accounts.spotify.com/api/token"
    auth_response = requests.post(AUTH_URL, {
        'grant_type': 'client_credentials',
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
    })

    auth_response_data = auth_response.json()
    access_token = auth_response_data['access_token']

    if auth_response.status_code == 200:
        print("Query token grant Successful")
        return {
            "Authorization": "Bearer {token}".format(token=access_token)}
    else:
        print(f"Query token grant not Successful {auth_response_data.reason}")
        return None


def init_work(playlist, input_file):
    ACCESS_TOKEN = configuration_data.get_access_token()
    REFRESH_TOKEN = configuration_data.get_refresh_token()
    # get the list of tracks from a file
    track_list = track_input.init(input_file)
    headers = get_token_for_query()
    for track in track_list:
        track.track_id = getTrackID(track.artist, track.name, track.album,
                                    headers)

    # if access token from config is not populated, call method to get
    # ACCESS and REFRESH TOKENS. Write to disk.

    # if there is currently no entry in the configuration json file for the
    # access token, use the authentication and Spotify application information
    # to get an access token. The response also includes a refresh token.
    # Extract both elements from the response and store them.
    # Access tokens are needed for operations involving specific users.

    if len(ACCESS_TOKEN) < 1:
        TokenJSON = getTokenForAuth()
        REFRESH_TOKEN = TokenJSON["refresh_token"]
        ACCESS_TOKEN = TokenJSON["access_token"]
        configuration_data.update_config(refresh_tkn=REFRESH_TOKEN,
                                         access_tkn=ACCESS_TOKEN)

    # Access tokens expire generally in an hour of issuance.
    # use the stored refresh token to retrieve and store an updated access
    # token.
    TokenJSON = refreshToken(REFRESH_TOKEN)
    ACCESS_TOKEN = TokenJSON["access_token"]
    # Note that the refreshToken call only returns
    # a new access token, not a refresh token as the Spotify docs seem
    # to indicate.
    configuration_data.update_config(access_tkn=ACCESS_TOKEN)
    # create the new playlist using the access token and user id
    playlist_ID = createPlaylist(ACCESS_TOKEN, USER_ID, playlist)

    # iterate through the list of tracks and add to the playlist individually.
    # maybe a future optimization to utilize the ability to add up to
    # 100 tracks with one call.
    for track in track_list:
        add_track_to_playlist(playlist_ID, track.track_id, ACCESS_TOKEN)


if __name__ == "__main__":
    """ Provide a command line interface to the application
        Arguments:
           playlist_name {str} -- the name for your new Spotify playlist.
           input_file {str} -- your input file containing tracks to add
        Returns:
           str -- the file path to the output image.
    """

    parser = argparse.ArgumentParser(description='Spotify Playlist Adder')
    parser.add_argument('--playlist_name', type=str,
                        help='the name for your new Spotify playlist',
                        default=None)
    parser.add_argument('--input_file', type=str,
                        help='your input file containing tracks to add; must '
                             'be .docx, .csv or .pdx',
                        default=None)
    args = parser.parse_args()
    init_work(args.playlist_name, args.input_file)
