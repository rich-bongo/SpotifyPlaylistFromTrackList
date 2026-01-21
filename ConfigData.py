import json
import sys
import os


def needed_config_value_not_found(item):
    print(f"A required configuration item was not found {item}..."
          f" Terminating script")
    sys.exit()


def update_config(**kwargs):
    """
    A method used to update configuration data
    can be used to update:
     - refresh token
     - access token
     - Spotify user id
    """

    config_data = load_config()
    if kwargs:
        for key, value in kwargs.items():

            if key == "refresh_tkn":
                config_data['REFRESH_TOKEN'] = value
            if key == "access_tkn":
                config_data['ACCESS_TOKEN'] = value
            if key == "user_id":
                config_data['UID'] = value
            with open('config\\config_data.json', 'w') as f:
                json.dump(config_data, f, indent=4)


def load_config():
    path = 'config'
    fname = 'config_data.json'
    full_path = os.path.join(path, fname)
    try:
        with open(full_path, 'r') as f:
            config_data = json.load(f)
            return config_data
    except FileNotFoundError:
        print("configuration file: config\\config_data.json not found..."
              "terminating")
        sys.exit()

    except json.JSONDecodeError:
        print(
            f"Error: Could not decode JSON from {path}")
        return None


def get_client_id():
    """
    A method to retrieve Spotify Client ID (as assigned when the spotify
    application was created)
    :return: Client ID
    """
    config_data = load_config()
    if bool(config_data['CLIENT_ID']) is False:
        needed_config_value_not_found("CLIENT ID")
    return config_data['CLIENT_ID']


def get_user_id():
    """
    A method to retrieve the Spotify user ID
    :return: Spotifiy user ID
    """
    config_data = load_config()
    if bool(config_data['UID']) is False:
        needed_config_value_not_found("UID")
    return config_data['UID']


def get_callback():
    """
    A method to retrieve the callback address as was created with the
    Spotify application
    :return: Callback URL
    """
    config_data = load_config()
    if bool(config_data['CALLBACK']) is False:
        needed_config_value_not_found("CALLBACK")
    return config_data['CALLBACK']


def get_scope():
    """
    A method to retrieve the scope that was requested when the Spotify
    application was authenticated by the user.
    :return: application scope
    """
    config_data = load_config()
    if bool(config_data['SCOPE']) is False:
        needed_config_value_not_found("SCOPE")
    return config_data['SCOPE']


def get_authcode():
    """
    A method to get the authorization code. This value was returned to the
    callback URL when the Spotify application was authenticated by the user.
    :return: authorization code
    """
    config_data = load_config()
    if bool(config_data['AUTH_CODE']) is False:
        needed_config_value_not_found("AUTH_CODE")
    return config_data['AUTH_CODE']


def get_access_token():
    """
    a method to get the access token. Access tokens are generally valid for
    1 hr, after which time they need to be refreshed using the refresh token.
    These are need for Spotify API calls that involve specific user accounts.
    :return: Access Token
    """
    config_data = load_config()
    return config_data['ACCESS_TOKEN']


def get_refresh_token():
    """
       a method to get the refresh token. Refresh tokens are needed once the
       access token expires and are used to obtain an updated access token.
       In this way, the user is not forced to authenticate
       repeatedly.
       :return: Access Token
       """
    config_data = load_config()
    return config_data['REFRESH_TOKEN']


def get_client_secret():
    """
        A method to retrieve Spotify Client secret (as assigned when the spotify
        application was created)
        :return: Client Secret
        """
    config_data = load_config()
    if bool(config_data['CLIENT_SECRET']) is False:
        needed_config_value_not_found("CLIENT_SECRET")
    return config_data['CLIENT_SECRET']
