from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase
from .models import User, MemberProfile

PASSWORD = "Strong-pass-123"

class AuthTests(APITestCase):

    def register(self, **overrides):
        data = {
            "email": "ana@example.com",
            "password": PASSWORD,
            "first_name": "Ana",
            "last_name": "Petrova",
            "phone": "070123456",
        }
        data.update(overrides)
        return self.client.post(reverse("register"), data, format = "json")

    def login_as(self, access):
        self.client.credentials(HTTP_AUTHORIZATION = f"Bearer {access}")

    def test_register_returns_tokens_and_user(self):
        res = self.register()
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertIn("access", res.data)
        self.assertIn("refresh", res.data)
        self.assertEqual(res.data["user"]["role"], "member")

    def test_register_gym_account(self):
        res = self.register(email="gym@example.com", role="gym")
        self.assertEqual(res.data["user"]["role"], "gym")

    def test_duplicate_email_rejected_any_case(self):
        self.register()
        res = self.register(email="ANA@example.com")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_weak_password_rejected(self):
        res = self.register(password="123")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("password", res.data)

    def test_login_and_me(self):
        self.register()
        res = self.client.post(reverse("login"), {"email": "Ana@Example.com", "password": PASSWORD}, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.login_as(res.data["access"])
        me = self.client.get(reverse("me"))
        self.assertEqual(me.status_code, status.HTTP_200_OK)
        self.assertEqual(me.data["email"], "ana@example.com")

    def test_wrong_password_rejected(self):
        self.register()
        res = self.client.post(reverse("login"), {"email": "ana@example.com", "password": "wrong"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_me_requires_login(self):
        self.assertEqual(self.client.get(reverse("me")).status_code, status.HTTP_401_UNAUTHORIZED)

    def test_cannot_change_own_role(self):
        self.login_as(self.register().data["access"])
        self.client.patch(reverse("me"), {"role": "gym"}, format="json")
        self.assertEqual(User.objects.get().role, "member")

    def test_logout_blocks_refresh_token(self):
        tokens = self.register().data
        res = self.client.post(reverse("logout"), {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        res = self.client.post(reverse("token-refresh"), {"refresh": tokens["refresh"]}, format="json")
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_delete_account_needs_password(self):
        self.login_as(self.register().data["access"])
        res = self.client.delete(reverse("me"), {"password": "wrong"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        res = self.client.delete(reverse("me"), {"password": PASSWORD}, format="json")
        self.assertEqual(res.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(User.objects.exists())

class MemberProfileTests(APITestCase):

    def setUp(self):
        self.member = User.objects.create_user(email="member@example.com", password=PASSWORD)
        self.gym = User.objects.create_user(email="gym@example.com", password=PASSWORD, role="gym")
        self.url = reverse("member-profile")  #takes url name to return actual url

    def test_first_get_creates_empty_profile(self):
        self.client.force_authenticate(self.member)

        res = self.client.get(self.url)

        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data["target_protein_g"], 0)
        self.assertIsNone(res.data["height_cm"])
        self.assertTrue(MemberProfile.objects.filter(user=self.member).exists())

    def test_update_profile(self):
        self.client.force_authenticate(self.member)
        res = self.client.patch(self.url, {
            "height_cm": 180,
            "weight_kg": 82.5,
            "phase": "cut",
            "workout_type": "bodybuilding",
            "target_protein_g": 160,
            "target_carbs_g": 380,
            "target_fat_g": 40,
        }, format="json")
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        body = res.json() #converts to Python data
        self.assertEqual(body["weight_kg"], 82.5)  # a number, not "82.5"
        self.assertEqual(body["phase"], "cut")
        self.assertEqual(body["target_protein_g"], 160)

    def test_partial_update_keeps_other_fields(self):
        self.client.force_authenticate(self.member)
        self.client.patch(self.url, {"height_cm": 180, "phase": "bulk"}, format="json")
        res = self.client.patch(self.url, {"phase": "cut"}, format="json")
        self.assertEqual(res.data["height_cm"], 180)
        self.assertEqual(res.data["phase"], "cut")

    def test_invalid_values_rejected(self):
        self.client.force_authenticate(self.member)
        res = self.client.patch(self.url, {"phase": "shred", "height_cm": 999}, format="json")
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn("phase", res.data)
        self.assertIn("height_cm", res.data)

    def test_gym_account_not_allowed(self):
        self.client.force_authenticate(self.gym)
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_403_FORBIDDEN)

    def test_requires_login(self):
        self.assertEqual(self.client.get(self.url).status_code, status.HTTP_401_UNAUTHORIZED)

