import base64

from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import check_password
from django.test import TestCase
from rest_framework.test import APIClient

from .models import (
    Category,
    ItemLifecycle,
    Owner,
    Platform,
    WardrobeApparelListing,
    WardrobeItem,
)


class OwnerScopedAPITests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.alice = user_model.objects.create_user(
            username="alice", password="alice-password"
        )
        self.bob = user_model.objects.create_user(
            username="bob", password="bob-password"
        )
        self.admin = user_model.objects.create_user(
            username="admin", password="admin-password", is_staff=True
        )
        self.alice_owner = Owner.objects.create(
            user=self.alice,
            first_name="Alice",
            email="alice@example.com",
        )
        self.bob_owner = Owner.objects.create(
            user=self.bob,
            first_name="Bob",
            email="bob@example.com",
        )
        self.category = Category.objects.create(name="Jackets")
        self.lifecycle = ItemLifecycle.objects.create(lifecycle="OWN")
        self.platform = Platform.objects.create(name="Marketplace")
        self.alice_item = self.create_item(self.alice_owner, "Alice jacket")
        self.bob_item = self.create_item(self.bob_owner, "Bob jacket")
        self.alice_listing = self.create_listing(self.alice_owner, self.alice_item)
        self.bob_listing = self.create_listing(self.bob_owner, self.bob_item)

    def create_item(self, owner, item_name):
        return WardrobeItem.objects.create(
            item=item_name,
            category=self.category,
            brand="Example",
            material="Cotton",
            primary_color="Blue",
            lifecycle=self.lifecycle,
            owner=owner,
        )

    def create_listing(self, owner, wardrobe_item):
        return WardrobeApparelListing.objects.create(
            wardrobe_item=wardrobe_item,
            platform=self.platform,
            asking_price="25.00",
            currency="USD",
            owner=owner,
        )

    def authenticated_client(self, user, password):
        client = APIClient()
        credentials = base64.b64encode(
            f"{user.username}:{password}".encode()
        ).decode()
        client.credentials(HTTP_AUTHORIZATION=f"Basic {credentials}")
        return client

    def test_api_requires_basic_authentication(self):
        response = APIClient().get("/app/wardrobe-items/")

        self.assertEqual(response.status_code, 401)

    def test_registration_persists_user_and_linked_owner(self):
        response = APIClient().post(
            "/app/register/",
            {
                "username": "new-user",
                "password": "S0me-R@ndom-Strong-Value!95",
                "email": "new-user@example.com",
                "first_name": "New",
                "last_name": "User",
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.data)
        self.assertNotIn("password", response.data)
        user = get_user_model().objects.get(username="new-user")
        self.assertTrue(check_password("S0me-R@ndom-Strong-Value!95", user.password))
        self.assertEqual(user.wardrobe_owner.email, "new-user@example.com")
        self.assertFalse(user.is_staff)

    def test_non_admin_sees_only_owned_items_and_listings(self):
        client = self.authenticated_client(self.alice, "alice-password")

        items_response = client.get("/app/wardrobe-items/")
        listings_response = client.get("/app/wardrobe-apparel-listings/")

        self.assertEqual(items_response.status_code, 200)
        self.assertEqual(
            [item["id"] for item in items_response.data], [self.alice_item.id]
        )
        self.assertEqual(listings_response.status_code, 200)
        self.assertEqual(
            [listing["id"] for listing in listings_response.data],
            [self.alice_listing.id],
        )

    def test_non_admin_cannot_create_listing_for_another_owners_item(self):
        client = self.authenticated_client(self.alice, "alice-password")

        response = client.post(
            "/app/wardrobe-apparel-listings/",
            {
                "wardrobe_item_id": self.bob_item.id,
                "platform_id": self.platform.id,
                "asking_price": "30.00",
                "currency": "USD",
                "listed_at": None,
                "sold_at": None,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(WardrobeApparelListing.objects.count(), 2)

    def test_non_admin_listing_creation_assigns_the_authenticated_owner(self):
        client = self.authenticated_client(self.alice, "alice-password")

        response = client.post(
            "/app/wardrobe-apparel-listings/",
            {
                "wardrobe_item_id": self.alice_item.id,
                "platform_id": self.platform.id,
                "asking_price": "30.00",
                "currency": "USD",
                "listed_at": None,
                "sold_at": None,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.data)
        listing = WardrobeApparelListing.objects.get(id=response.data["id"])
        self.assertEqual(listing.owner, self.alice_owner)
        self.assertEqual(listing.status, "DRAFT")

    def test_admin_sees_all_items_and_listings(self):
        client = self.authenticated_client(self.admin, "admin-password")

        items_response = client.get("/app/wardrobe-items/")
        listings_response = client.get("/app/wardrobe-apparel-listings/")

        self.assertEqual(len(items_response.data), 2)
        self.assertEqual(len(listings_response.data), 2)

    def test_non_admin_creation_assigns_the_authenticated_owner(self):
        client = self.authenticated_client(self.alice, "alice-password")

        response = client.post(
            "/app/wardrobe-items/",
            {
                "item": "New jacket",
                "category_id": self.category.id,
                "brand": "Example",
                "material": "Cotton",
                "primary_color": "Black",
                "lifecycle_id": self.lifecycle.id,
                "notes": None,
                "owner_id": self.bob_owner.id,
            },
            format="json",
        )

        self.assertEqual(response.status_code, 201, response.data)
        self.assertEqual(
            WardrobeItem.objects.get(id=response.data["id"]).owner,
            self.alice_owner,
        )

    def test_unlinked_user_sees_no_records_and_cannot_create_items(self):
        user = get_user_model().objects.create_user(
            username="unlinked", password="unlinked-password"
        )
        client = self.authenticated_client(user, "unlinked-password")

        list_response = client.get("/app/wardrobe-items/")
        create_response = client.post(
            "/app/wardrobe-items/",
            {
                "item": "Unlinked jacket",
                "category_id": self.category.id,
                "brand": "Example",
                "material": "Wool",
                "primary_color": "Black",
                "lifecycle_id": self.lifecycle.id,
                "notes": None,
            },
            format="json",
        )

        self.assertEqual(list_response.status_code, 200)
        self.assertEqual(list_response.data, [])
        self.assertEqual(create_response.status_code, 403)

    def test_non_admin_cannot_list_owner_records(self):
        client = self.authenticated_client(self.alice, "alice-password")

        response = client.get("/app/owners/")

        self.assertEqual(response.status_code, 403)
