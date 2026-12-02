from django.contrib import admin #imports admin
from django.urls import path, include #import url routes and connect another URL config file

urlpatterns = [
    path("admin/", admin.site.urls), #admin panel
    path("api/v1/", include("accounts.urls")) #
]
