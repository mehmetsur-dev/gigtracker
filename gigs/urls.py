from django.urls import path
from .views import GigListView, GigDetailView

urlpatterns = [
    path('', GigListView.as_view(), name='gig-list'),
    path('gig/<int:pk>/', GigDetailView.as_view(), name='gig-detail'),
]