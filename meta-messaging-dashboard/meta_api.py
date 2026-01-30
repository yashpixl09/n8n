"""
Meta/WhatsApp Business API Integration Service
Handles OAuth flow, template fetching, and message sending
"""
import json
import requests
from datetime import datetime, timedelta
from urllib.parse import urlencode
from typing import Optional, Dict, List, Any, Tuple


class MetaAPIError(Exception):
    """Custom exception for Meta API errors"""
    def __init__(self, message: str, error_code: Optional[str] = None, error_subcode: Optional[str] = None):
        self.message = message
        self.error_code = error_code
        self.error_subcode = error_subcode
        super().__init__(self.message)


class MetaAPIService:
    """Service class for Meta/WhatsApp Business API interactions"""
    
    def __init__(self, app_id: str, app_secret: str, redirect_uri: str):
        self.app_id = app_id
        self.app_secret = app_secret
        self.redirect_uri = redirect_uri
        self.api_version = 'v18.0'
        self.base_url = f'https://graph.facebook.com/{self.api_version}'
        self.auth_url = f'https://www.facebook.com/{self.api_version}/dialog/oauth'
    
    def get_authorization_url(self, state: str) -> str:
        """
        Generate the Meta OAuth authorization URL
        
        Args:
            state: A unique state string for CSRF protection
            
        Returns:
            The authorization URL to redirect the user to
        """
        params = {
            'client_id': self.app_id,
            'redirect_uri': self.redirect_uri,
            'state': state,
            'scope': ','.join([
                'whatsapp_business_management',
                'whatsapp_business_messaging',
                'business_management',
            ]),
            'response_type': 'code',
        }
        return f'{self.auth_url}?{urlencode(params)}'
    
    def exchange_code_for_token(self, code: str) -> Dict[str, Any]:
        """
        Exchange the authorization code for an access token
        
        Args:
            code: The authorization code from Meta OAuth
            
        Returns:
            Dictionary containing access_token and expires_in
        """
        params = {
            'client_id': self.app_id,
            'client_secret': self.app_secret,
            'redirect_uri': self.redirect_uri,
            'code': code,
        }
        
        response = requests.get(f'{self.base_url}/oauth/access_token', params=params)
        data = response.json()
        
        if 'error' in data:
            raise MetaAPIError(
                data['error'].get('message', 'Failed to exchange code for token'),
                data['error'].get('code'),
                data['error'].get('error_subcode')
            )
        
        return data
    
    def get_long_lived_token(self, short_lived_token: str) -> Dict[str, Any]:
        """
        Exchange a short-lived token for a long-lived token
        
        Args:
            short_lived_token: The short-lived access token
            
        Returns:
            Dictionary containing the long-lived access_token and expires_in
        """
        params = {
            'grant_type': 'fb_exchange_token',
            'client_id': self.app_id,
            'client_secret': self.app_secret,
            'fb_exchange_token': short_lived_token,
        }
        
        response = requests.get(f'{self.base_url}/oauth/access_token', params=params)
        data = response.json()
        
        if 'error' in data:
            raise MetaAPIError(
                data['error'].get('message', 'Failed to get long-lived token'),
                data['error'].get('code'),
                data['error'].get('error_subcode')
            )
        
        return data
    
    def get_user_info(self, access_token: str) -> Dict[str, Any]:
        """
        Get the Meta user information
        
        Args:
            access_token: Valid access token
            
        Returns:
            User information dictionary
        """
        params = {
            'fields': 'id,name,email',
            'access_token': access_token,
        }
        
        response = requests.get(f'{self.base_url}/me', params=params)
        data = response.json()
        
        if 'error' in data:
            raise MetaAPIError(
                data['error'].get('message', 'Failed to get user info'),
                data['error'].get('code'),
                data['error'].get('error_subcode')
            )
        
        return data
    
    def get_whatsapp_business_accounts(self, access_token: str) -> List[Dict[str, Any]]:
        """
        Get WhatsApp Business Accounts associated with the user
        
        Args:
            access_token: Valid access token
            
        Returns:
            List of WhatsApp Business Accounts
        """
        # First get the businesses the user has access to
        params = {
            'fields': 'id,name,owned_whatsapp_business_accounts{id,name,currency,timezone_id}',
            'access_token': access_token,
        }
        
        response = requests.get(f'{self.base_url}/me/businesses', params=params)
        data = response.json()
        
        if 'error' in data:
            raise MetaAPIError(
                data['error'].get('message', 'Failed to get WhatsApp Business Accounts'),
                data['error'].get('code'),
                data['error'].get('error_subcode')
            )
        
        # Extract WhatsApp Business Accounts
        waba_list = []
        for business in data.get('data', []):
            wabas = business.get('owned_whatsapp_business_accounts', {}).get('data', [])
            for waba in wabas:
                waba['business_id'] = business['id']
                waba['business_name'] = business['name']
                waba_list.append(waba)
        
        return waba_list
    
    def get_phone_numbers(self, access_token: str, waba_id: str) -> List[Dict[str, Any]]:
        """
        Get phone numbers associated with a WhatsApp Business Account
        
        Args:
            access_token: Valid access token
            waba_id: WhatsApp Business Account ID
            
        Returns:
            List of phone numbers
        """
        params = {
            'fields': 'id,display_phone_number,verified_name,quality_rating,status',
            'access_token': access_token,
        }
        
        response = requests.get(f'{self.base_url}/{waba_id}/phone_numbers', params=params)
        data = response.json()
        
        if 'error' in data:
            raise MetaAPIError(
                data['error'].get('message', 'Failed to get phone numbers'),
                data['error'].get('code'),
                data['error'].get('error_subcode')
            )
        
        return data.get('data', [])
    
    def get_message_templates(self, access_token: str, waba_id: str) -> List[Dict[str, Any]]:
        """
        Get message templates for a WhatsApp Business Account
        
        Args:
            access_token: Valid access token
            waba_id: WhatsApp Business Account ID
            
        Returns:
            List of message templates
        """
        templates = []
        url = f'{self.base_url}/{waba_id}/message_templates'
        params = {
            'fields': 'id,name,language,status,category,components',
            'access_token': access_token,
            'limit': 100,
        }
        
        while url:
            response = requests.get(url, params=params)
            data = response.json()
            
            if 'error' in data:
                raise MetaAPIError(
                    data['error'].get('message', 'Failed to get message templates'),
                    data['error'].get('code'),
                    data['error'].get('error_subcode')
                )
            
            templates.extend(data.get('data', []))
            
            # Handle pagination
            paging = data.get('paging', {})
            url = paging.get('next')
            params = {}  # Params are included in the next URL
        
        return templates
    
    def send_template_message(
        self,
        access_token: str,
        phone_number_id: str,
        to_phone: str,
        template_name: str,
        language_code: str = 'en_US',
        components: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Send a template message via WhatsApp
        
        Args:
            access_token: Valid access token
            phone_number_id: The sender's phone number ID
            to_phone: Recipient's phone number (with country code, no +)
            template_name: Name of the approved template
            language_code: Language code (e.g., 'en_US')
            components: Optional template components with variable values
            
        Returns:
            API response with message ID
        """
        url = f'{self.base_url}/{phone_number_id}/messages'
        
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json',
        }
        
        payload = {
            'messaging_product': 'whatsapp',
            'to': to_phone,
            'type': 'template',
            'template': {
                'name': template_name,
                'language': {
                    'code': language_code,
                },
            },
        }
        
        if components:
            payload['template']['components'] = components
        
        response = requests.post(url, headers=headers, json=payload)
        data = response.json()
        
        if 'error' in data:
            raise MetaAPIError(
                data['error'].get('message', 'Failed to send message'),
                data['error'].get('code'),
                data['error'].get('error_subcode')
            )
        
        return data
    
    def send_text_message(
        self,
        access_token: str,
        phone_number_id: str,
        to_phone: str,
        message_text: str,
        preview_url: bool = False
    ) -> Dict[str, Any]:
        """
        Send a text message via WhatsApp (only to users who have messaged you first)
        
        Args:
            access_token: Valid access token
            phone_number_id: The sender's phone number ID
            to_phone: Recipient's phone number
            message_text: The message text
            preview_url: Whether to show URL previews
            
        Returns:
            API response with message ID
        """
        url = f'{self.base_url}/{phone_number_id}/messages'
        
        headers = {
            'Authorization': f'Bearer {access_token}',
            'Content-Type': 'application/json',
        }
        
        payload = {
            'messaging_product': 'whatsapp',
            'recipient_type': 'individual',
            'to': to_phone,
            'type': 'text',
            'text': {
                'preview_url': preview_url,
                'body': message_text,
            },
        }
        
        response = requests.post(url, headers=headers, json=payload)
        data = response.json()
        
        if 'error' in data:
            raise MetaAPIError(
                data['error'].get('message', 'Failed to send message'),
                data['error'].get('code'),
                data['error'].get('error_subcode')
            )
        
        return data
    
    def debug_token(self, access_token: str) -> Dict[str, Any]:
        """
        Debug/inspect an access token
        
        Args:
            access_token: The token to debug
            
        Returns:
            Token debug information
        """
        params = {
            'input_token': access_token,
            'access_token': f'{self.app_id}|{self.app_secret}',
        }
        
        response = requests.get(f'{self.base_url}/debug_token', params=params)
        data = response.json()
        
        if 'error' in data:
            raise MetaAPIError(
                data['error'].get('message', 'Failed to debug token'),
                data['error'].get('code'),
                data['error'].get('error_subcode')
            )
        
        return data.get('data', {})
