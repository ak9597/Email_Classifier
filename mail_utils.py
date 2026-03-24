import json
import msal
import requests

CLIENT_ID = "e36beb87-c6ae-4ae5-b867-f364f1c62dad"
CLIENT_SECRET = "29f85ddf-4787-4240-b034-b5b4f755c041"
TENANT_ID = "4ecd958c-a12f-45ac-95d6-ab307820bddb"
AUTHORITY = f"https://login.microsoftonline.com/{TENANT_ID}"
MAIL_USERNAME = "demo.catalytics@catalyticsdatum.com"
ACCESS_TOKEN = None

def get_access_token():
    app = msal.PublicClientApplication(
        CLIENT_ID,
        authority=AUTHORITY,
    )

    result = app.acquire_token_interactive(scopes=['User.Read'], prompt="login")
    
    if "access_token" in result:
        ACCESS_TOKEN = result['access_token']
        return ACCESS_TOKEN
    else:
        raise Exception("Failed to acquire token", result.get("error"), result.get("error_description"))
    
def mail_extract(access_token = None):
    msg_dict = {}
    if access_token is None:
        access_token = get_access_token()

    endpoint = f'https://graph.microsoft.com/v1.0/me/mailfolders/inbox/messages'
    headers = {"Authorization": f"Bearer {access_token}"}
    response = requests.get(endpoint,headers=headers)
    messages = response.json()

    # sender_address = [msg['sender']['emailAddress']['address'] for msg in messages['value']]
    # sender_name = [msg['sender']['emailAddress']['name'] for msg in messages['value']]
    # subject = [msg['subject'] for msg in messages['value']]
    # body = [msg['body']['content'] for msg in messages['value']]
    # msg_id = [msg['id'] for msg in messages['value']]

    # print(f'{sender_address=}')
    for msg in messages['value']:
        sender_address = msg['sender']['emailAddress']['address']
        subject = msg['subject'] 
        body = msg['body']['content'] 
        msg_id = msg['id']

        msg_dict[msg_id] = [sender_address, subject, body]

    return msg_dict

def send_email(subject, recipient, body, msg_id, access_token = None):
    if access_token is None:
        access_token = get_access_token()

    headers = {
        'Authorization': f'Bearer {access_token}',
        'Content-Type': 'application/json'
    }
    email_data = {
        "message": {
            "subject": subject,
            "body": {
                "contentType": "Text",
                "content": body
            },
            "from": {
                "emailAddress": {
                    "address": MAIL_USERNAME
                }
            },
            "toRecipients": [
                {
                    "emailAddress": {
                        "address": recipient
                    }
                }
            ]
        }
    }
    user_endpoint = f'https://graph.microsoft.com/v1.0/me/messages/{msg_id}/replyAll'
    response = requests.post(
        user_endpoint,
        headers=headers,
        data=json.dumps(email_data)
    )
    if response.status_code != 202:
        raise Exception(f"Error sending email: {response.status_code} - {response.text}")
