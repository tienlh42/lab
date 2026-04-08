from django.urls import path

from .views import UserDetailAPIView, UserListCreateAPIView

urlpatterns = [
    # path("", UserListCreateAPIView.as_view(), name="user-list-create"),
    # path("<int:user_id>/", UserDetailAPIView.as_view(), name="user-detail"),
]