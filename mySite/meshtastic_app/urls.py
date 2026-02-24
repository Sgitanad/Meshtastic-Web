from django.urls import path
from .views import dashboard, delete_message, delete_all_messages
from . import views

urlpatterns = [
    path("", dashboard, name="dashboard"),

    path("thermal/", views.thermal_page, name="thermal"),
    path("messages/", views.messages_page, name="messages"),
    path("nodes/", views.nodes_page, name="nodes"),

    path("delete/<int:message_id>/", delete_message, name="delete_message"),
    path("delete_all/", delete_all_messages, name="delete_all_messages"),
]
