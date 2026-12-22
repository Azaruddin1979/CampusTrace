
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings

from .models import LostItem, FoundItem, ItemMatch


# =====================================
# NORMALIZE ITEM NAME
# =====================================

def normalize_item_name(name):
    return " ".join(name.strip().lower().split())


# =====================================
# CREATE MATCH AND SEND EMAIL
# =====================================

def create_match(lost, found):

    match, created = ItemMatch.objects.get_or_create(
        lost_item=lost,
        found_item=found
    )

    if match.email_sent:
        return

    if not lost.user or not found.user:
        print("Match found, but user details are missing.")
        return

    lost_email = lost.user.email.strip()
    found_email = found.user.email.strip()

    if not lost_email or not found_email:
        print("Email address missing.")
        return

    subject = "CampusTrace - Match Found!"

    message = f"""
Hello,

Good News! CampusTrace found a matching item.

LOST ITEM:
Name: {lost.item_name}
Description: {lost.description}

FOUND ITEM:
Name: {found.item_name}
Description: {found.description}

LOST ITEM OWNER:
Username: {lost.user.username}
Email: {lost_email}

FOUND ITEM OWNER:
Username: {found.user.username}
Email: {found_email}

Please contact each other and verify ownership.

Thank you,
CampusTrace Team
"""

    try:
        sent_count = send_mail(
            subject,
            message,
            settings.DEFAULT_FROM_EMAIL,
            [lost_email, found_email],
            fail_silently=False
        )

        if sent_count > 0:
            match.email_sent = True
            match.save(update_fields=['email_sent'])
            print("Match notification sent successfully!")

    except Exception as e:
        print("Email sending failed:", e)


# =====================================
# AUTOMATIC ITEM MATCHING
# =====================================

def check_item_match(item, item_type):

    item_name = normalize_item_name(item.item_name)

    if item_type == 'lost':

        matching_items = FoundItem.objects.all()

        for found in matching_items:

            found_name = normalize_item_name(found.item_name)

            if item_name == found_name:
                create_match(item, found)

    elif item_type == 'found':

        matching_items = LostItem.objects.all()

        for lost in matching_items:

            lost_name = normalize_item_name(lost.item_name)

            if item_name == lost_name:
                create_match(lost, item)


# =====================================
# CHECK ALL EXISTING MATCHES
# =====================================

def check_all_item_matches():

    lost_items = LostItem.objects.all()

    for lost in lost_items:
        check_item_match(lost, 'lost')


# =====================================
# HOME PAGE
# =====================================

@login_required
def home(request):

    check_all_item_matches()

    lost_items = LostItem.objects.all()
    found_items = FoundItem.objects.all()

    matched_items = ItemMatch.objects.select_related(
        'lost_item',
        'found_item',
        'lost_item__user',
        'found_item__user'
    ).order_by('-created_at')

    context = {
        'lost_count': lost_items.count(),
        'found_count': found_items.count(),
        'matched_count': matched_items.count(),
        'matched_items': matched_items,
        'match_found': matched_items.exists()
    }

    return render(request, 'items/home.html', context)


# =====================================
# LOST ITEMS
# =====================================

@login_required
def lost_item(request):

    if request.method == 'POST':

        item = LostItem.objects.create(
            user=request.user,
            item_name=request.POST['item_name'].strip(),
            description=request.POST['description'],
            image=request.FILES.get('image')
        )

        check_item_match(item, 'lost')

        return redirect('lost')

    search = request.GET.get('search')

    items = LostItem.objects.all()

    if search:
        items = items.filter(item_name__icontains=search)

    return render(request, 'items/lost.html', {'items': items})


# =====================================
# FOUND ITEMS
# =====================================

@login_required
def found_item(request):

    if request.method == 'POST':

        item = FoundItem.objects.create(
            user=request.user,
            item_name=request.POST['item_name'].strip(),
            description=request.POST['description'],
            image=request.FILES.get('image')
        )

        check_item_match(item, 'found')

        return redirect('found')

    search = request.GET.get('search')

    items = FoundItem.objects.all()

    if search:
        items = items.filter(item_name__icontains=search)

    return render(request, 'items/found.html', {'items': items})


# =====================================
# DELETE LOST ITEM
# =====================================

@login_required
def delete_item(request, id):

    item = get_object_or_404(LostItem, id=id)
    item.delete()

    return redirect('lost')


# =====================================
# REGISTER
# =====================================

def register(request):

    if request.method == 'POST':

        username = request.POST['username']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']

        if password != confirm_password:
            return render(request, 'items/register.html',
                          {'error': 'Passwords do not match'})

        if User.objects.filter(username=username).exists():
            return render(request, 'items/register.html',
                          {'error': 'Username already exists'})

        if User.objects.filter(email=email).exists():
            return render(request, 'items/register.html',
                          {'error': 'Email already registered'})

        User.objects.create_user(
            username=username,
            email=email,
            password=password
        )

        return redirect('login')

    return render(request, 'items/register.html')


# =====================================
# LOGIN
# =====================================

def user_login(request):

    if request.method == 'POST':

        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(
            request,
            username=username,
            password=password
        )

        if user is not None:
            login(request, user)
            return redirect('/items/')

        return render(
            request,
            'items/login.html',
            {'error': 'Invalid username or password'}
        )

    return render(request, 'items/login.html')


# =====================================
# LOGOUT
# =====================================

@login_required
def user_logout(request):

    logout(request)
    return redirect('login')


# =====================================
# EDIT LOST ITEM
# =====================================

@login_required
def edit_item(request, id):

    item = get_object_or_404(LostItem, id=id)

    if request.method == 'POST':

        item.item_name = request.POST['item_name'].strip()
        item.description = request.POST['description']

        image = request.FILES.get('image')

        if image:
            item.image = image

        item.save()

        check_item_match(item, 'lost')

        return redirect('lost')

    return render(request, 'items/edit.html', {'item': item})


# =====================================
# DELETE FOUND ITEM
# =====================================

@login_required
def delete_found_item(request, id):

    item = get_object_or_404(FoundItem, id=id)
    item.delete()

    return redirect('found')


# =====================================
# EDIT FOUND ITEM
# =====================================

@login_required
def edit_found_item(request, id):

    item = get_object_or_404(FoundItem, id=id)

    if request.method == 'POST':

        item.item_name = request.POST['item_name'].strip()
        item.description = request.POST['description']

        if request.FILES.get('image'):
            item.image = request.FILES['image']

        item.save()

        check_item_match(item, 'found')

        return redirect('found')

    return render(
        request,
        'items/edit_found.html',
        {'item': item}
    )
