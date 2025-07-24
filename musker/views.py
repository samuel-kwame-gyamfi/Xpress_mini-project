from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Profile, Meep
from .forms import MeepForm, SignUpForm, ProfilePicForm
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User

def home(request):
    form = MeepForm(request.POST or None)
    if request.user.is_authenticated:
        if request.method == "POST" and form.is_valid():
            meep = form.save(commit=False)
            meep.user = request.user
            meep.save()
            messages.success(request, "Your Meep Has Been Posted!")
            return redirect('home')

    meeps = Meep.objects.all().order_by("-created_at")
    context = {"meeps": meeps}
    if request.user.is_authenticated:
        context["form"] = form
    return render(request, 'home.html', context)

def profile_list(request):
    if request.user.is_authenticated:
        profiles = Profile.objects.exclude(user=request.user)
        return render(request, 'profile_list.html', {"profiles": profiles})
    messages.error(request, "You Must Be Logged In To View This Page...")
    return redirect('home')

def follow(request, pk):
    if request.user.is_authenticated:
        profile = get_object_or_404(Profile, user_id=pk)
        request.user.profile.follows.add(profile)
        messages.success(request, f"You Have Successfully Followed {profile.user.username}")
        return redirect(request.META.get("HTTP_REFERER"))
    messages.error(request, "You Must Be Logged In To View This Page...")
    return redirect('home')

def unfollow(request, pk):
    if request.user.is_authenticated:
        profile = get_object_or_404(Profile, user_id=pk)
        request.user.profile.follows.remove(profile)
        messages.success(request, f"You Have Successfully Unfollowed {profile.user.username}")
        return redirect(request.META.get("HTTP_REFERER"))
    messages.error(request, "You Must Be Logged In To View This Page...")
    return redirect('home')

# UPDATED: Changed to accept username instead of pk
def profile(request, username):
    if not request.user.is_authenticated:
        messages.error(request, "You Must Be Logged In To View This Page...")
        return redirect('home')

    # Get user by username, then get their profile
    profile_user = get_object_or_404(User, username=username)
    profile = get_object_or_404(Profile, user=profile_user)
    meeps = Meep.objects.filter(user=profile_user).order_by("-created_at")

    if request.method == "POST":
        action = request.POST.get('follow')
        if action == "unfollow":
            request.user.profile.follows.remove(profile)
        elif action == "follow":
            request.user.profile.follows.add(profile)
        request.user.profile.save()

    return render(request, "profile.html", {"profile": profile, "meeps": meeps})

# ADDED: Alternative profile view that accepts pk (for backward compatibility)
def profile_by_pk(request, pk):
    if not request.user.is_authenticated:
        messages.error(request, "You Must Be Logged In To View This Page...")
        return redirect('home')

    profile = get_object_or_404(Profile, user_id=pk)
    meeps = Meep.objects.filter(user_id=pk).order_by("-created_at")

    if request.method == "POST":
        action = request.POST.get('follow')
        if action == "unfollow":
            request.user.profile.follows.remove(profile)
        elif action == "follow":
            request.user.profile.follows.add(profile)
        request.user.profile.save()

    return render(request, "profile.html", {"profile": profile, "meeps": meeps})

def followers(request, pk):
    if request.user.is_authenticated and request.user.id == pk:
        profile = get_object_or_404(Profile, user_id=pk)
        return render(request, 'followers.html', {"profiles": profile})
    messages.error(request, "That's Not Your Profile Page...")
    return redirect('home')

def follows(request, pk):
    if request.user.is_authenticated and request.user.id == pk:
        profile = get_object_or_404(Profile, user_id=pk)
        return render(request, 'follows.html', {"profiles": profile})
    messages.error(request, "That's Not Your Profile Page...")
    return redirect('home')

def login_user(request):
    if request.method == "POST":
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, "You Have Been Logged In! Get MEEPING!")
            return redirect('home')
        messages.error(request, "There was an error logging in. Please Try Again...")
        return redirect('login')
    return render(request, "login.html", {})

def logout_user(request):
    logout(request)
    messages.success(request, "You Have Been Logged Out. Sorry to Meep You Go...")
    return redirect('home')

def register_user(request):
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, "You have successfully registered! Welcome!")
        return redirect('home')
    return render(request, "register.html", {'form': form})

def update_user(request):
    if not request.user.is_authenticated:
        messages.error(request, "You Must Be Logged In To View That Page...")
        return redirect('home')

    current_user = request.user
    profile_user = get_object_or_404(Profile, user=current_user)
    user_form = SignUpForm(request.POST or None, request.FILES or None, instance=current_user)
    profile_form = ProfilePicForm(request.POST or None, request.FILES or None, instance=profile_user)

    if user_form.is_valid() and profile_form.is_valid():
        user_form.save()
        profile_form.save()
        login(request, current_user)
        messages.success(request, "Your Profile Has Been Updated!")
        return redirect('home')

    return render(request, "update_user.html", {'user_form': user_form, 'profile_form': profile_form})

def meep_like(request, pk):
    if request.user.is_authenticated:
        meep = get_object_or_404(Meep, id=pk)
        if meep.likes.filter(id=request.user.id).exists():
            meep.likes.remove(request.user)
        else:
            meep.likes.add(request.user)
        return redirect(request.META.get("HTTP_REFERER"))
    messages.error(request, "You Must Be Logged In To View That Page...")
    return redirect('home')

def meep_show(request, pk):
    meep = get_object_or_404(Meep, id=pk)
    return render(request, "show_meep.html", {'meep': meep})

def delete_meep(request, pk):
    if not request.user.is_authenticated:
        messages.error(request, "Please Log In To Continue...")
        return redirect('home')

    meep = get_object_or_404(Meep, id=pk)
    if request.user == meep.user:
        meep.delete()
        messages.success(request, "The Meep Has Been Deleted!")
    else:
        messages.error(request, "You Don't Own That Meep!!")
    return redirect(request.META.get("HTTP_REFERER"))

def edit_meep(request, pk):
    if not request.user.is_authenticated:
        messages.error(request, "Please Log In To Continue...")
        return redirect('home')

    meep = get_object_or_404(Meep, id=pk)
    if request.user != meep.user:
        messages.error(request, "You Don't Own That Meep!!")
        return redirect('home')

    form = MeepForm(request.POST or None, instance=meep)
    if request.method == "POST" and form.is_valid():
        updated_meep = form.save(commit=False)
        updated_meep.user = request.user
        updated_meep.save()
        messages.success(request, "Your Meep Has Been Updated!")
        return redirect('home')

    return render(request, "edit_meep.html", {'form': form, 'meep': meep})

def search(request):
    if request.method == "POST":
        search = request.POST['search']
        searched = Meep.objects.filter(body__icontains=search)
        return render(request, 'search.html', {'search': search, 'searched': searched})
    return render(request, 'search.html', {})