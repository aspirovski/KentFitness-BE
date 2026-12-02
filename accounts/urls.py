from django.urls import path #define URL routes
from rest_framework_simplejwt.views import TokenBlacklistView, TokenRefreshView #BlackList for logout
from .views import LoginView, MeView, RegisterView, MemberProfileView

urlpatterns = [
    path("auth/register/", RegisterView.as_view(), name = "register"),
    path("auth/login/", LoginView.as_view(), name = "login"),
    path("auth/refresh/", TokenRefreshView.as_view(), name = "token-refresh"),
    path("auth/logout/", TokenBlacklistView.as_view(), name = "logout"),
    path("me/", MeView.as_view(), name = "me"),
    path("me/profile/", MemberProfileView.as_view(), name = "member-profile"),

]
