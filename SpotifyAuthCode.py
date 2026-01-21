from urllib.parse import urlencode
import random
import string
import webbrowser
import ConfigData

"""
This code is run to authenticate the application to a spotify user. It should 
only need to be run once for a given user. See readme for details.
"""


def generate_state():
    """
    a method to create a random string for auth call state
    :return: random string of 16 chars
    """
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(16))


cd = ConfigData
cd.load_config()
CLIENT_ID = cd.get_client_id()
CALLBACK = cd.get_callback()
SCOPE = cd.get_scope()

# Request user Authorization
auth_dict = {'client_id': CLIENT_ID, 'response_type': 'code',
             'redirect_uri': CALLBACK, 'scope': SCOPE,
             'state': generate_state()}

# log into spotify - authorization code
webbrowser.open(
    "https://accounts.spotify.com/authorize?" + urlencode(auth_dict))
