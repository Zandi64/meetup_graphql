import requests

from requests_oauthlib import OAuth2Session

# Replace these values with your app's credentials
client_id = 'unfr77ndtpoj3rsbb16uqrmcp7'
client_secret = 'ejfhit44n20g2pnpk9p3fhme4r'
redirect_uri = 'https://www.meetup.com/chris'

# OAuth 2.0 endpoints
authorization_base_url = 'https://secure.meetup.com/oauth2/authorize'
token_url = 'https://secure.meetup.com/oauth2/access'

# Create an OAuth2 session
meetup = OAuth2Session(client_id, redirect_uri=redirect_uri)

# Redirect user to Meetup for authorization
authorization_url, state = meetup.authorization_url(authorization_base_url)
print('Please go to this URL and authorize access:', authorization_url)

# Get the authorization verifier code from the callback URL
redirect_response = input('Paste the full redirect URL here: ')

# Fetch the access token
token = meetup.fetch_token(token_url, authorization_response=redirect_response, client_secret=client_secret)

# Use the token to access protected resources
response = meetup.get('https://api.meetup.com/self')
print(response.json())
