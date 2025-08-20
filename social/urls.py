# social/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.Home.as_view(), name='home'),
    path('post/new/', views.PostCreateView.as_view(), name='post_create'),
    path('post/<int:pk>/', views.PostDetailView.as_view(), name='post_detail'),
    path('friends/', views.FriendListView.as_view(), name='friend_list'),
    
    # User search and profiles
    path('search/', views.UserSearchView.as_view(), name='user_search'),
    path('users/', views.UserListView.as_view(), name='user_list'),
    path('users/<int:user_id>/', views.user_profile, name='user_profile'),
    
    # Friend requests
    path('friend-requests/', views.friend_requests, name='friend_requests'),  # Fixed: friend_requests not friend_requests_view
    path('friend-request/send/<int:user_id>/', views.send_friend_request, name='send_friend_request'),
    path('friend-request/accept/<int:request_id>/', views.accept_friend_request, name='accept_friend_request'),
    path('friend-request/reject/<int:request_id>/', views.reject_friend_request, name='reject_friend_request'),
    path('friend-request/cancel/<int:request_id>/', views.cancel_friend_request, name='cancel_friend_request'),
    path('friend-request/cancel-by-user/<int:user_id>/', views.cancel_friend_request_by_user, name='cancel_friend_request_by_user'),
    
    # Friend management
    path('friend/remove/<int:user_id>/', views.remove_friend, name='remove_friend'),
    
    # Post interactions
    path('post/<int:post_id>/like/', views.like_post, name='like_post'),
    path('post/<int:post_id>/comment/', views.add_comment, name='add_comment'),
]