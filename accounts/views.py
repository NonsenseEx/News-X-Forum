from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from payments.models import Order, UserAccess

from .forms import SignUpForm


def signup(request):
    if request.user.is_authenticated:
        return redirect("core:home")

    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserAccess.objects.get_or_create(user=user)
            login(request, user)
            return redirect("core:home")
    else:
        form = SignUpForm()
    return render(request, "accounts/signup.html", {"form": form})


@login_required
def profile(request):
    access, _ = UserAccess.objects.get_or_create(user=request.user)
    orders = Order.objects.filter(user=request.user).select_related("news")[:10]
    return render(request, "accounts/profile.html", {"access": access, "orders": orders})
