import requests
import datetime as dt

# Step 1: Set up your client ID, client secret, and redirect URI
# autorization data
# See Password Vault

# Event data
group_urlname = "volleytriemli"
event_price = 9
max_invoice = 180
afterDateTime = "2026-01-01T15:00:00Z"
beforeDateTime = "2026-02-01T15:00:00Z"
cancelDeadline = 12  # hours


# Step 2: Redirect the user to the authorization URL
# authorization_url = f"{authorization_base_url}?response_type=code&client_id={client_id}&redirect_uri={redirect_uri}&scope=YOUR_SCOPES"
# print(f"Please go to {authorization_url} and authorize access.")

# Step 3: Get the authorization code from the callback URL

# authorization_code = input('Enter the authorization code: ')

# Step 4: Exchange the authorization code for an access token
# data = {
#    'grant_type': 'authorization_code',
#    'code': authorization_code,
#    'redirect_uri': redirect_uri,
#    'client_id': client_id,
#    'client_secret': client_secret
# }

# response = requests.post(token_url, data=data)
# token_response = response.json()

# Step 5: Extract the access token
# access_token = token_response.get('access_token')
# print(f"Access Token: {access_token}")


def is_date_between(start_date_str, end_date_str, check_date_str):
    # Convert strings to datetime objects
    start_date = dt.datetime.strptime(start_date_str, "%Y-%m-%d")
    end_date = dt.datetime.strptime(end_date_str, "%Y-%m-%d")
    check_date = dt.datetime.fromisoformat(check_date_str).replace(tzinfo=None)

    # Check if the check_date is between start_date and end_date
    return start_date <= check_date <= end_date


def write_messages_to_file(file_name, message):
    with open(file_name, "a", encoding="utf-8") as file:
        file.write(message + "\n")


def create_text_block(name, count, beforeDateTime, afterDateTime):
    invoice = count * event_price
    if invoice > max_invoice:
        invoice = max_invoice

    text_block = f"""
    Hi {name}

    Some time has passed since a last invoice has been sent.

    This invoice covers {beforeDateTime} until {afterDateTime}

    Payment terms:
    - CHF {event_price}.- per event
    - If you exceed more than 20 RSVPs per year you pay no more than CHF 180.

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

    Cheers
    Chris

    Note: 
    This text was automatically generated. If you have any remarks about the invoice please contact me.

    """
    return text_block


def get_events(group_urlname, afterDateTime, beforeDateTime):
    query = """
        query($groupUrlname: String!,$afterDateTime: DateTime!, $beforeDateTime: DateTime!) {
                groupByUrlname(urlname: $groupUrlname) {
                    id
                    name
                    events (filter: {status: PAST, afterDateTime: $afterDateTime, beforeDateTime: $beforeDateTime } ){
                        totalCount
                        pageInfo {
                                    endCursor
                                }
                        edges {
                            node {
                                id
                                title
                                description
                                dateTime
                            }
                        }
                    }
                }
            }
    """

    variables = {
        "groupUrlname": group_urlname,
        "afterDateTime": afterDateTime,
        "beforeDateTime": beforeDateTime,
    }

    headers = {"Connection": "keep-alive", "Content-Type": "application/json"}

    response = requests.post(
        "https://api.meetup.com/gql-ext",
        json={"query": query, "variables": variables},
        headers=headers,
    )

    if response.status_code == 200:
        events = response.json()["data"]["groupByUrlname"]["events"]["edges"]
        return [event["node"] for event in events]
    else:
        print(f"Query failed with status code {response.status_code}")
        return []


def get_rsvps(event_id):
    query = """
            query GetEventsRSVPs($eventId: ID!) {
            event(id: $eventId) {
                title
                rsvps(filter: {rsvpStatus: [YES, NO]}) {
                totalCount
                attendedCount
                pageInfo {
                    endCursor
                }
                edges {
                    node {
                    id
                    status
                    updated
                    member {
                        id
                        name
                    }
                    }
                }
                }
            }
            }
    """

    variables = {"eventId": event_id}

    headers = {"Connection": "keep-alive", "Content-Type": "application/json"}

    response = requests.post(
        "https://api.meetup.com/gql-ext",
        json={"query": query, "variables": variables},
        headers=headers,
    )

    if response.status_code == 200:
        rsvps = response.json()["data"]["event"]["rsvps"]["edges"]
        return [rsvp["node"] for rsvp in rsvps]
    else:
        print(f"Query failed with status code {response.status_code}")
        return []


def aggregate_rsvps(events):
    rsvp_counts = {}

    for event in events:
        deadline = dt.datetime.fromisoformat(event["dateTime"]) - dt.timedelta(
            hours=cancelDeadline
        )

        print(f"Event on {event['dateTime']} ")
        rsvps = get_rsvps(event["id"])
        for rsvp in rsvps:
            user_id = rsvp["member"]["id"]
            user_name = rsvp["member"]["name"]
            if user_id not in rsvp_counts:
                rsvp_counts[user_id] = {
                    "name": user_name,
                    "count": 0,
                    "late_cancels": 0,
                }
            if rsvp["status"] == "YES":
                rsvp_counts[user_id]["count"] += 1
            updated = dt.datetime.fromisoformat(rsvp["updated"])
            if rsvps["status"] == "NO" and updated >= deadline:
                rsvp_counts[user_id]["late_cancels"] += 1

    return rsvp_counts


def main():
    events = get_events(group_urlname, afterDateTime, beforeDateTime)
    rsvp_counts = aggregate_rsvps(events)

    print(f"RSVP counts for {group_urlname} :")
    rsvp_counts = dict(
        sorted(rsvp_counts.items(), key=lambda item: item[1]["name"].lower())
    )
    total_invoice = 0
    for user_id, info in rsvp_counts.items():
        print(
            f"(ID: {user_id}): Name: {info['name']} Number of event visited {info['count']} RSVPs"
        )
        if info["late_cancels"] > 0:
            print(
                f"  Cancelled within {cancelDeadline} hours {info["late_cancels"]} times."
            )

        invoice = info["count"] * event_price
        if (invoice) > max_invoice:
            invoice = max_invoice
        total_invoice = total_invoice + invoice

        #    membership_info = create_text_block(info['name'], info['count'])
        write_messages_to_file(
            "message_file.txt",
            create_text_block(
                info["name"], info["count"], beforeDateTime, afterDateTime
            ),
        )

    print(f"total invoice {total_invoice}")
    #    print(f"Message {create_text_block(info['name'], info['count'])}")


if __name__ == "__main__":
    main()
