from django.contrib import admin

from django.urls import (
    path,
    include
)


urlpatterns = [

    # --------------------------------
    # ADMIN
    # --------------------------------
    path(
        "admin/",
        admin.site.urls
    ),

    # --------------------------------
    # HOME + CHATBOT
    # --------------------------------
    path(
        "",
        include("chatbot.urls")
    ),

    # --------------------------------
    # OPTIONAL API ROUTE
    # --------------------------------
    path(
        "api/",
        include("chatbot.urls")
    ),
]