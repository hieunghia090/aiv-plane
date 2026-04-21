# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

# Python imports
import os
from datetime import datetime, timedelta
from urllib.parse import quote, urlencode

import jwt
import pytz

# Module imports
from plane.authentication.adapter.error import AUTHENTICATION_ERROR_CODES, AuthenticationException
from plane.authentication.adapter.oauth import OauthAdapter
from plane.license.utils.instance_value import get_configuration_value


DEFAULT_MS365_SCOPES = "openid profile email"


def get_ms365_sso_configuration():
    return get_configuration_value(
        [
            {
                "key": "IS_MS365_SSO_ENABLED",
                "default": os.environ.get("IS_MS365_SSO_ENABLED", "0"),
            },
            {
                "key": "MS365_TENANT_ID",
                "default": os.environ.get("MS365_TENANT_ID", ""),
            },
            {
                "key": "MS365_CLIENT_ID",
                "default": os.environ.get("MS365_CLIENT_ID", ""),
            },
            {
                "key": "MS365_CLIENT_SECRET",
                "default": os.environ.get("MS365_CLIENT_SECRET", ""),
            },
            {
                "key": "MS365_SCOPES",
                "default": os.environ.get("MS365_SCOPES", DEFAULT_MS365_SCOPES),
            },
            {
                "key": "MS365_DISPLAY_NAME",
                "default": os.environ.get("MS365_DISPLAY_NAME", "Microsoft 365"),
            },
        ]
    )


def is_ms365_sso_available():
    (
        IS_MS365_SSO_ENABLED,
        MS365_TENANT_ID,
        MS365_CLIENT_ID,
        MS365_CLIENT_SECRET,
        _MS365_SCOPES,
        _MS365_DISPLAY_NAME,
    ) = get_ms365_sso_configuration()
    return (
        IS_MS365_SSO_ENABLED == "1"
        and bool(MS365_TENANT_ID)
        and bool(MS365_CLIENT_ID)
        and bool(MS365_CLIENT_SECRET)
    )


class Microsoft365SSOProvider(OauthAdapter):
    provider = "ms365"
    default_scope = DEFAULT_MS365_SCOPES

    def __init__(self, request, code=None, state=None, callback=None, redirect_path="/auth/ms365/callback/"):
        (
            _IS_MS365_SSO_ENABLED,
            MS365_TENANT_ID,
            MS365_CLIENT_ID,
            MS365_CLIENT_SECRET,
            MS365_SCOPES,
            _MS365_DISPLAY_NAME,
        ) = get_ms365_sso_configuration()

        if not (MS365_TENANT_ID and MS365_CLIENT_ID and MS365_CLIENT_SECRET):
            raise AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["MS365_SSO_NOT_CONFIGURED"],
                error_message="MS365_SSO_NOT_CONFIGURED",
            )

        self.tenant_id = str(MS365_TENANT_ID).strip().strip("/")
        self.authority_url = f"https://login.microsoftonline.com/{quote(self.tenant_id, safe='')}"
        self.token_url = f"{self.authority_url}/oauth2/v2.0/token"
        self.userinfo_url = "https://graph.microsoft.com/oidc/userinfo"
        self.jwks_url = f"{self.authority_url}/discovery/v2.0/keys"
        self.issuer = f"{self.authority_url}/v2.0"
        self.id_token_claims = {}

        client_id = MS365_CLIENT_ID
        client_secret = MS365_CLIENT_SECRET
        scope = MS365_SCOPES or self.default_scope
        redirect_uri = f"{'https' if request.is_secure() else 'http'}://{request.get_host()}{redirect_path}"
        url_params = {
            "client_id": client_id,
            "scope": scope,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "response_mode": "query",
            "state": state,
        }
        auth_url = f"{self.authority_url}/oauth2/v2.0/authorize?{urlencode(url_params)}"

        super().__init__(
            request,
            self.provider,
            client_id,
            scope,
            redirect_uri,
            auth_url,
            self.token_url,
            self.userinfo_url,
            client_secret,
            code,
            callback=callback,
        )

    def _validate_id_token(self, id_token):
        if not id_token:
            raise AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["MS365_SSO_PROVIDER_ERROR"],
                error_message="MS365_SSO_PROVIDER_ERROR",
            )

        try:
            signing_key = jwt.PyJWKClient(self.jwks_url).get_signing_key_from_jwt(id_token)
            return jwt.decode(
                id_token,
                signing_key.key,
                algorithms=["RS256"],
                audience=self.client_id,
                issuer=self.issuer,
                options={"require": ["exp", "iat", "iss", "aud", "sub"]},
            )
        except Exception:
            self.logger.warning("Error validating Microsoft 365 SSO ID token")
            raise AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["MS365_SSO_PROVIDER_ERROR"],
                error_message="MS365_SSO_PROVIDER_ERROR",
            )

    def set_token_data(self):
        data = {
            "code": self.code,
            "client_id": self.client_id,
            "client_secret": self.client_secret,
            "redirect_uri": self.redirect_uri,
            "grant_type": "authorization_code",
            "scope": self.scope,
        }
        token_response = self.get_user_token(data=data, headers={"Accept": "application/json"})
        self.id_token_claims = self._validate_id_token(token_response.get("id_token"))
        super().set_token_data(
            {
                "access_token": token_response.get("access_token"),
                "refresh_token": token_response.get("refresh_token", None),
                "access_token_expired_at": (
                    datetime.now(tz=pytz.utc) + timedelta(seconds=token_response.get("expires_in"))
                    if token_response.get("expires_in")
                    else None
                ),
                "refresh_token_expired_at": (
                    datetime.now(tz=pytz.utc) + timedelta(seconds=token_response.get("refresh_expires_in"))
                    if token_response.get("refresh_expires_in")
                    else None
                ),
                "id_token": token_response.get("id_token", ""),
            }
        )

    def get_user_response(self):
        return self.id_token_claims

    def set_user_data(self):
        user_info_response = self.get_user_response()
        email = (
            user_info_response.get("email")
            or user_info_response.get("preferred_username")
            or user_info_response.get("upn")
        )
        provider_id = user_info_response.get("sub")

        if not provider_id or not email:
            raise AuthenticationException(
                error_code=AUTHENTICATION_ERROR_CODES["MS365_SSO_PROVIDER_ERROR"],
                error_message="MS365_SSO_PROVIDER_ERROR",
            )

        super().set_user_data(
            {
                "email": email,
                "user": {
                    "provider_id": provider_id,
                    "email": email,
                    "avatar": "",
                    "first_name": user_info_response.get("given_name") or user_info_response.get("name"),
                    "last_name": user_info_response.get("family_name", ""),
                    "display_name": user_info_response.get("name"),
                    "is_password_autoset": True,
                },
            }
        )
