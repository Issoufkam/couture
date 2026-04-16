from django.contrib.auth.views import LoginView as DjangoLoginView
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.forms import AuthenticationForm
from django import forms

class CustomAuthenticationForm(AuthenticationForm):
    username = forms.CharField(max_length=254, widget=forms.TextInput(attrs={
        'placeholder': 'Téléphone ou Email',
        'autocomplete': 'off',
    }))
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'placeholder': 'Mot de passe',
        'autocomplete': 'off',
    }))

    def clean(self):
        username = self.cleaned_data.get('username')
        if username:
            username = username.strip()
            if username.startswith('0'):
                username = '+225' + username[1:]
            self.cleaned_data['username'] = username
        return super().clean()

class CustomLoginView(DjangoLoginView):
    template_name = 'admin/login.html'
    authentication_form = CustomAuthenticationForm
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['site_header'] = 'Mon Couturier'
        context['site_title'] = 'Mon Couturier'
        return context
