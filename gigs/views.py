from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView
from .models import Gig, Client
from django.views.generic import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy

class GigListView(LoginRequiredMixin, ListView):
    model = Gig
    template_name = 'gigs/gig_list.html'
    context_object_name = 'gigs'

    def get_queryset(self):
        return Gig.objects.filter(user=self.request.user).order_by('-date_created')


class GigDetailView(LoginRequiredMixin, DetailView):
    model = Gig
    template_name = 'gigs/gig_detail.html'

    def get_queryset(self):
        return Gig.objects.filter(user=self.request.user)


class UserClientFormMixin:
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['client'].queryset = Client.objects.filter(user=self.request.user)
        return form



class GigCreateView(LoginRequiredMixin, UserClientFormMixin, CreateView):
    model = Gig
    fields = ['client', 'title', 'description', 'price', 'status', 'deadline', 'is_paid']
    template_name = 'gigs/gig_form.html'
    success_url = reverse_lazy('gig-list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


class GigUpdateView(LoginRequiredMixin, UserClientFormMixin, UpdateView):
    model = Gig
    fields = ['client', 'title', 'description', 'price', 'status', 'deadline', 'is_paid']
    template_name = 'gigs/gig_form.html'
    success_url = reverse_lazy('gig-list')


    def get_queryset(self):
        return Gig.objects.filter(user=self.request.user)


class GigDeleteView(LoginRequiredMixin, DeleteView):
    model = Gig
    template_name = 'gigs/gig_confirm_delete.html'
    success_url = reverse_lazy('gig-list')

    def get_queryset(self):
        return Gig.objects.filter(user=self.request.user)
