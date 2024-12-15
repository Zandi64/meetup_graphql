import requests
from requests.auth import HTTPBasicAuth
import webbrowser
import datetime
from datetime import datetime

# Step 1: Set up your client ID, client secret, and redirect URI
#autorization data
client_id = 'unfr77ndtpoj3rsbb16uqrmcp7'
client_secret = 'ejfhit44n20g2pnpk9p3fhme4r'
redirect_uri = 'https://www.meetup.com/chris'
authorization_base_url = 'https://secure.meetup.com/oauth2/authorize'
token_url = 'https://secure.meetup.com/oauth2/access'
group_urlname = 'volleytriemli'

#Event data
group_urlname = 'volleytriemli'
event_price = 10
start_date = "2023-09-01"
end_date = "2024-08-31"


# Step 2: Redirect the user to the authorization URL
#authorization_url = f"{authorization_base_url}?response_type=code&client_id={client_id}&redirect_uri={redirect_uri}&scope=YOUR_SCOPES"
#print(f"Please go to {authorization_url} and authorize access.")

# Step 3: Get the authorization code from the callback URL

#authorization_code = input('Enter the authorization code: ')

# Step 4: Exchange the authorization code for an access token
#data = {
#    'grant_type': 'authorization_code',
#    'code': authorization_code,
#    'redirect_uri': redirect_uri,
#    'client_id': client_id,
#    'client_secret': client_secret
#}

#response = requests.post(token_url, data=data)
#token_response = response.json()

# Step 5: Extract the access token
#access_token = token_response.get('access_token')
#print(f"Access Token: {access_token}")

def is_date_between(start_date_str, end_date_str, check_date_str):
    # Convert strings to datetime objects
    start_date = datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = datetime.strptime(end_date_str, "%Y-%m-%d")
    check_date = datetime.fromisoformat(check_date_str).replace(tzinfo=None)

    
    # Check if the check_date is between start_date and end_date
    return start_date <= check_date <= end_date

def write_messages_to_file(file_name, message):
    with open(file_name, 'a', encoding='utf-8') as file:
            file.write(message + '\n')

def create_text_block(name, count):
    invoice = count * event_price
    if invoice > 200:
        invoice = 200

    text_block = f"""
    Hi {name}

    Some time has passed since a last invoice has been sent.

    This invoice covers 01.09.2023 until 31.08.2024.

    Payment terms:
    - CHF 10.- per event
    - If you exceed more than 20 RSVPs per year you pay no more than CHF 200.

    You visited {count} events

    Your invoice:
    -------------
    CHF {invoice}
    -------------


    Payment options
    ===============
    Twint 079 174 25 23
    or
    Bank transfer
    IBAN CH 1000 2232 2312 6650 M2U
    Bank UBS, ZUERICH
    BIC UBSWCHZH80A
    or
    Paypal
    christian@zandbergen.ch
    or
    Wise
    079 174 25 23
    christian@zandbergen.ch

    Merry XMas and a good start in 2025!
    Chris

    Note: 
    This text was automatically generated. If you have any remarks about the invoice please contact me.

    """
    return text_block

def get_events(group_urlname):
    query = """
        query($groupUrlname: String!) {
        groupByUrlname(urlname: $groupUrlname) {
            pastEvents (input: { first: 464, reverse: false }){
                count
                edges {
                    node {
                        id
                        title
                        description
                        going
                        dateTime
                    }
                }
            }
        }
    }
    """

    variables = {
        "groupUrlname": group_urlname
    }

    headers = {
        'Connection': 'keep-alive',
        'Content-Type': 'application/json'
    }

    response = requests.post(
        'https://api.meetup.com/gql',
        json={'query': query, 'variables': variables},
        headers=headers
    )

    if response.status_code == 200:
        events = response.json()['data']['groupByUrlname']['pastEvents']['edges']
        return [event['node'] for event in events]
    else:
        print(f"Query failed with status code {response.status_code}")
        return []
    


def get_rsvps(event_id):
    query = """
        query GetEventsRSVPs($eventId: ID!){
            event(id: $eventId){
                title
                going
                tickets {
                    edges {
                        node {
                            id
                            user {
                                id 
                                name
                            }
                            createdAt
                        }
                    }
                }
            }

        }
    """

    variables = {
        "eventId": event_id
    }


    headers = {
        'Connection': 'keep-alive',
        'Content-Type': 'application/json'


    }

    response = requests.post(
        'https://api.meetup.com/gql',
        json={'query': query, 'variables': variables},
        headers=headers
    )

    if response.status_code == 200:
        rsvps = response.json()['data']['event']['tickets']['edges']
        return [rsvp['node'] for rsvp in rsvps]
    else:
        print(f"Query failed with status code {response.status_code}")
        return []
    
def aggregate_rsvps(events):
    rsvp_counts = {}

    for event in events:
        if is_date_between(start_date, end_date, event['dateTime']): 
            print(f"Event on {event['dateTime']} with {event['going']} rsvps")
            rsvps = get_rsvps(event['id'])
            for rsvp in rsvps:
                user_id = rsvp['user']['id']
                user_name = rsvp['user']['name']
                if user_id not in rsvp_counts:
                    rsvp_counts[user_id] = {'name': user_name, 'count': 0}
                rsvp_counts[user_id]['count'] += 1

    return rsvp_counts


events = get_events(group_urlname)
rsvp_counts = aggregate_rsvps(events)

print(f"RSVP counts for {group_urlname} :")
rsvp_counts = dict(sorted(rsvp_counts.items(), key=lambda item: item[1]['name'].lower()))
for user_id, info in rsvp_counts.items():
    print(f"(ID: {user_id}): Name: {info['name']} Number of event visited {info['count']} RSVPs")
    #    membership_info = create_text_block(info['name'], info['count'])
    write_messages_to_file('message_file.txt', create_text_block(info['name'], info['count']))
#    print(f"Message {create_text_block(info['name'], info['count'])}")

