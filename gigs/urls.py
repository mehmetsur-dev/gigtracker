from django.urls import path
from .views import (
    GigListView,
    GigDetailView,
    GigCreateView,
    GigUpdateView,
    GigDeleteView,
    ClientCreateView
)
urlpatterns = [
    path('', GigListView.as_view(), name='gig-list'),
    path('gig/<int:pk>/', GigDetailView.as_view(), name='gig-detail'),
    path('gig/new/', GigCreateView.as_view(), name='gig-create'),
    path('gig/<int:pk>/update/', GigUpdateView.as_view(), name='gig-update'),
    path('gig/<int:pk>/delete/', GigDeleteView.as_view(), name='gig-delete'),
    path('client/new/', ClientCreateView.as_view(), name='client-create')
]