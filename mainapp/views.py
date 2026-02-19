from django.shortcuts import render, redirect
from news.models import News  
from datahub.models import Lewenilotu, TutuVakalotu
from events.models import Event 
from django.utils import timezone
from documents.models import Document 
import json
from django.core.serializers.json import DjangoJSONEncoder
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth import login, logout, authenticate
from django.contrib import messages
from django.contrib.auth.decorators import login_required



def login_view(request):
    """
    Handle user login
    """
    # If user is already authenticated, redirect to home
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                
                # Redirect to 'next' parameter if it exists, otherwise go to home
                next_url = request.GET.get('next', '/')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password.')
        else:
            messages.error(request, 'Invalid username or password.')
    else:
        form = AuthenticationForm()
    
    context = {
        'form': form,
        'next': request.GET.get('next', '')
    }
    return render(request, 'registration/login.html', context)


@login_required
def logout_view(request):
    """
    Handle user logout
    """
    username = request.user.username
    logout(request)
    messages.success(request, f'You have been logged out successfully. Goodbye, {username}!')
    return redirect('home')


def signup_view(request):
    """
    Handle user registration
    """
    # If user is already authenticated, redirect to home
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            username = form.cleaned_data.get('username')
            
            # Log the user in after successful registration
            login(request, user)
            messages.success(request, f'Account created successfully! Welcome, {username}!')
            return redirect('home')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = UserCreationForm()
    
    return render(request, 'registration/signup.html', {'form': form})

def signup_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Account created successfully!')
            return redirect('home')  # or wherever you want to redirect
    else:
        form = UserCreationForm()
    
    return render(request, 'registration/signup.html', {'form': form})

def calendar_view(request):
    events = Event.objects.all()
    
    # Prepare data for FullCalendar (must be JSON serializable)
    events_data = [
        {
            'id': event.id,
            'title': event.title,
            'start': event.start_datetime.isoformat(),  # or date.isoformat() if no time
            'end': event.end_datetime.isoformat() if event.end_datetime else None,
            'url': event.get_absolute_url(),           # link to detail page
            'backgroundColor': event.color or "#e64141",  # optional
        }
        for event in events
    ]

    return render(request, 'calendar.html', {'events_json': events_data})


def home(request):
    now = timezone.now()
    # Latest news
    latest_news = News.objects.filter(is_published=True).order_by('-date_posted')[:6]

    # Total members
    total_members = Lewenilotu.objects.count()

     # Tutu Vakalotu breakdown
    siga_dina_count = Lewenilotu.objects.filter(tutu_vakalotu=TutuVakalotu.SIGA_DINA).count()
    siga_tuberi_count = Lewenilotu.objects.filter(tutu_vakalotu=TutuVakalotu.SIGA_TUBERI).count()

    # Upcoming events for calendar
    # Fetch next 6 upcoming events (adjust count as needed)
    upcoming_events = (
        Event.objects
        .filter(start__gte=now)
        .order_by('start')[:4]
    )



    events = Event.objects.all()
    events_data = [
        {
            'id': event.id,
            'title': event.title,
            'start': event.start.isoformat(),
            'end': event.end.isoformat() if event.end else None,
            'url': event.get_absolute_url(),
            'allDay': getattr(event, 'all_day', False),
            'extendedProps': {
                'description': event.description or '',
                'location': getattr(event, 'location', '') or '',
            }
        }
        for event in events
    ]

    # Latest public documents (show 6 most recent)
    latest_documents = Document.objects.filter(is_public=True).order_by('-upload_date')[:6]

    context = {
        'latest_news': latest_news,
        'events_json': json.dumps(events_data, cls=DjangoJSONEncoder),
        'latest_documents': latest_documents,  # ← added
        'total_members': total_members,
        'siga_dina_count': siga_dina_count,
        'siga_tuberi_count': siga_tuberi_count,
        'upcoming_events': upcoming_events,
    }

    return render(request, 'mainapp/home.html', context)



