from django.urls import path
from .views_updated import ticket_create, ticket_list, ticket_detail, staff_ticket_list, home, chat_create, send_message, chat_detail, chat_delete, stream_chat_response, save_response  # Updated to use views_updated

app_name = 'chat'

urlpatterns = [
    path('', home, name='home'), 
    path('chat/create/', chat_create, name='chat_create'),
    path('chat/<int:chat_id>/', chat_detail, name='detail'),
    path('chat/<int:chat_id>/send/', send_message, name='send'),
    path('chat/<int:chat_id>/stream/', stream_chat_response, name='stream'),  # New streaming endpoint
    path('chat/<int:chat_id>/save_response/', save_response, name='save_response'),  # New save response endpoint
    path('ticket/create/', ticket_create, name='ticket_create'),
    path('ticket/list/', ticket_list, name='ticket_list'),
    path('ticket/detail/<int:ticket_id>/', ticket_detail, name='ticket_detail'),
    path('ticket/staff/list/', staff_ticket_list, name='staff_ticket_list'),
    path('chat/<int:chat_id>/delete/', chat_delete, name='delete'),
]
