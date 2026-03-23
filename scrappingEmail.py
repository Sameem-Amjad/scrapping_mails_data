import os
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import re
import json

SCOPES = ['https://www.googleapis.com/auth/contacts.readonly']
def authenticate_people_api():
    creds = None

    if os.path.exists('token.json'):
        with open('token.json', 'r') as token_file:
            token_content = json.load(token_file)
            print(token_content)
            if 'installed' in token_content:
                creds = Credentials.from_authorized_user_info(token_content.get('installed', {}))
            else:
            # Handle the else case here, maybe by requesting authorization again
            # or any other logic suitable for your application.
                creds = Credentials.from_authorized_user_info(token_content)
                pass

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_config(token_content, SCOPES)
            creds = flow.run_local_server(port=0)

        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return creds
def get_contacts_with_photos():
    creds = authenticate_people_api()
    print("creds" ,creds)
    service = build('people', 'v1', credentials=creds)

    # Get a list of people (contacts) with photos
    results = service.people().connections().list(
        resourceName='people/me',
        pageSize=10,  # You can adjust the pageSize
        personFields='names,emailAddresses,photos'
    ).execute()

    contacts_with_photos = []

    for person in results.get('connections', []):
        if 'emailAddresses' in person and 'photos' in person:
            contact = {
                'name': person.get('names', [{}])[0].get('displayName', 'Unknown'),
                'email': person['emailAddresses'][0].get('value', ''),
                'photo_url': person['photos'][0].get('url', '')
            }
            contacts_with_photos.append(contact)

    return contacts_with_photos
def validate_email_with_photo(email, photo_url):
    # Add your email validation logic here
    # For a simple example, we check if the email contains '@'
    # You may want to use a more permissive email validation if needed
    if '@' in email and photo_url:
        return True
    return False

def main():
    contacts_with_photos = get_contacts_with_photos()

    for contact in contacts_with_photos:
        if validate_email_with_photo(contact['email'], contact['photo_url']):
            print(f"Name: {contact['name']}, Email: {contact['email']}, Photo URL: {contact['photo_url']}")
        else:
            print(f"Invalid Gmail or No Photo: {contact['email']}")

if __name__ == '__main__':
    main()
