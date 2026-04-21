# Copyright (c) 2023-present Plane Software, Inc. and contributors
# SPDX-License-Identifier: AGPL-3.0-only
# See the LICENSE file for details.

import uuid
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

import pytest
from django.core.cache import cache
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from plane.authentication.adapter.base import Adapter
from plane.authentication.adapter.error import AUTHENTICATION_ERROR_CODES
from plane.authentication.provider.oauth.ms365 import Microsoft365SSOProvider, is_ms365_sso_available
from plane.db.models import Account, User
from plane.license.models import Instance, InstanceConfiguration


@pytest.fixture(autouse=True)
def locmem_cache(settings):
    settings.WEB_URL = "http://testserver"
    settings.APP_BASE_URL = "http://testserver"
    settings.SPACE_BASE_URL = "http://testserver"
    settings.CACHES = {"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache"}}
    cache.clear()


@pytest.fixture
def django_client():
    return Client(HTTP_USER_AGENT="Mozilla/5.0")


def create_instance():
    return Instance.objects.create(
        instance_name="Test Instance",
        instance_id=str(uuid.uuid4()),
        current_version="1.0.0",
        domain="http://testserver",
        last_checked_at=timezone.now(),
        is_setup_done=True,
    )


def set_config(key, value, category="MS365"):
    return InstanceConfiguration.objects.update_or_create(
        key=key,
        defaults={
            "value": value,
            "category": category,
            "is_encrypted": False,
        },
    )


def configure_ms365_sso(enabled="1", sync="0"):
    set_config("IS_MS365_SSO_ENABLED", enabled)
    set_config("MS365_TENANT_ID", "00000000-0000-0000-0000-000000000000")
    set_config("MS365_CLIENT_ID", "11111111-1111-1111-1111-111111111111")
    set_config("MS365_CLIENT_SECRET", "secret")
    set_config("MS365_SCOPES", "openid profile email")
    set_config("MS365_DISPLAY_NAME", "Microsoft 365")
    set_config("ENABLE_MS365_SSO_SYNC", sync)


@pytest.mark.contract
class TestMicrosoft365SSOAuthentication:
    @pytest.mark.django_db
    def test_availability_requires_enabled_and_required_configuration(self):
        configure_ms365_sso(enabled="0")
        assert is_ms365_sso_available() is False

        InstanceConfiguration.objects.filter(key="IS_MS365_SSO_ENABLED").update(value="1")
        assert is_ms365_sso_available() is True

        InstanceConfiguration.objects.filter(key="MS365_CLIENT_SECRET").update(value="")
        assert is_ms365_sso_available() is False

    @pytest.mark.django_db
    def test_public_instance_info_exposes_availability_without_secret(self, django_client):
        create_instance()
        configure_ms365_sso(enabled="1")

        response = django_client.get(reverse("instance"))

        assert response.status_code == 200
        assert response.json()["config"]["is_ms365_sso_enabled"] is True
        assert response.json()["config"]["ms365_sso_display_name"] == "Microsoft 365"
        assert "MS365_CLIENT_SECRET" not in str(response.json())

    @pytest.mark.django_db
    def test_disabled_initiate_redirects_with_ms365_not_configured(self, django_client):
        create_instance()
        configure_ms365_sso(enabled="0")

        response = django_client.get(reverse("ms365-initiate"), follow=False)

        assert response.status_code == 302
        assert f"error_code={AUTHENTICATION_ERROR_CODES['MS365_SSO_NOT_CONFIGURED']}" in response.url

    @pytest.mark.django_db
    def test_invalid_callback_state_redirects_with_ms365_provider_error(self, django_client):
        create_instance()
        configure_ms365_sso(enabled="1")
        session = django_client.session
        session["state"] = "expected-state"
        session.save()

        response = django_client.get(
            reverse("ms365-callback"),
            {"code": "auth-code", "state": "unexpected-state"},
            follow=False,
        )

        assert response.status_code == 302
        assert f"error_code={AUTHENTICATION_ERROR_CODES['MS365_SSO_PROVIDER_ERROR']}" in response.url

    @pytest.mark.django_db
    def test_space_initiate_uses_space_callback_redirect_uri(self, django_client):
        create_instance()
        configure_ms365_sso(enabled="1")

        response = django_client.get(reverse("space-ms365-initiate"), follow=False)

        assert response.status_code == 302
        query_params = parse_qs(urlparse(response.url).query)
        assert query_params["redirect_uri"] == ["http://testserver/auth/spaces/ms365/callback/"]

    @pytest.mark.django_db
    @patch.object(
        Microsoft365SSOProvider,
        "_validate_id_token",
        return_value={
            "sub": "provider-subject",
            "email": "member@example.com",
            "given_name": "Member",
            "family_name": "Example",
            "name": "Member Example",
        },
    )
    @patch.object(
        Microsoft365SSOProvider,
        "get_user_token",
        return_value={"access_token": "access-token", "id_token": "id-token", "expires_in": 3600},
    )
    def test_successful_callback_creates_user_and_ms365_account(self, _mock_token, _mock_id_token, django_client):
        create_instance()
        configure_ms365_sso(enabled="1")
        session = django_client.session
        session["state"] = "expected-state"
        session.save()

        response = django_client.get(
            reverse("ms365-callback"),
            {"code": "auth-code", "state": "expected-state"},
            follow=False,
        )

        assert response.status_code == 302
        user = User.objects.get(email="member@example.com")
        assert user.first_name == "Member"
        assert Account.objects.filter(user=user, provider="ms365", provider_account_id="provider-subject").exists()
        assert "_auth_user_id" in django_client.session

    @pytest.mark.django_db
    def test_profile_sync_flag_is_read_from_ms365_configuration(self):
        configure_ms365_sso(enabled="1", sync="0")
        assert Adapter(request=None, provider="ms365").check_sync_enabled() is False

        InstanceConfiguration.objects.filter(key="ENABLE_MS365_SSO_SYNC").update(value="1")
        assert Adapter(request=None, provider="ms365").check_sync_enabled() is True
