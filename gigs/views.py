from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, DetailView
from .models import Gig, Client
from django.views.generic import CreateView, UpdateView, DeleteView
from django.urls import reverse_lazy
from django.db.models import Sum
from django import forms

class GigListView(LoginRequiredMixin, ListView):
    model = Gig
    template_name = 'gigs/gig_list.html'
    context_object_name = 'gigs'
    paginate_by = 5

    def get_queryset(self):
        queryset = Gig.objects.filter(user=self.request.user).order_by('-date_created')
        status = self.request.GET.get('status')
        q = self.request.GET.get('q')
        if status:
            queryset = queryset.filter(status=status)

        if q:
            queryset = queryset.filter(title__icontains=q)

        return queryset


    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        my_gigs = Gig.objects.filter(user=self.request.user)

        context['total_paid'] = my_gigs.filter(is_paid = True).aggregate(Sum('price'))['price__sum'] or 0
        context['total_unpaid'] = my_gigs.filter(is_paid = False).aggregate(Sum('price'))['price__sum'] or 0
        context['status_choices'] = Gig._meta.get_field('status').choices
        context['current_status'] = self.request.GET.get('status', '')
        context['search'] = self.request.GET.get('q', '')
        context['q'] = self.request.GET.get('q', '')
        context['status'] = self.request.GET.get('status', '')

        return context


class GigDetailView(LoginRequiredMixin, DetailView):
    model = Gig
    template_name = 'gigs/gig_detail.html'

    def get_queryset(self):
        return Gig.objects.filter(user=self.request.user)


class UserClientFormMixin:
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['client'].queryset = Client.objects.filter(user=self.request.user)
        form.fields['deadline'].widget = forms.DateInput(
            attrs={'type': 'date'},
            format='%Y-%m-%d',
        )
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


class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Client
    fields = ['name', 'email']
    template_name = 'gigs/client_form.html'
    success_url = reverse_lazy('gig-create')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)