from django.contrib.auth import login
from django.shortcuts import render, redirect
from .forms import SignUpForm


def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user,backend='accounts.backends.EmailOrUsernameBackend') 
            return redirect('expenses:category_list')  # Redirect to a success page after signup
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})