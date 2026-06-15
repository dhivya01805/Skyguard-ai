



from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.contrib.auth.views import LoginView, PasswordResetView, PasswordChangeView
from django.contrib import messages
from django.contrib.messages.views import SuccessMessageMixin
from django.views import View
from django.contrib.auth.decorators import login_required 
from django.contrib.auth import logout as auth_logout
import numpy as np
import joblib
from .forms import RegisterForm, LoginForm, UpdateUserForm, UpdateProfileForm


from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from django.forms import inlineformset_factory, models

from django.contrib import messages
from . models import UserImageModel
import joblib
import numpy as np
from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse
from .models import UserImageModel
from .forms import UserImageForm
import numpy as np
import joblib
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.shortcuts import render
from .forms import UserImageForm
from sklearn.metrics import precision_recall_curve
from django.shortcuts import render
from django.core.mail import EmailMessage

from django.shortcuts import render
from keras.models import load_model
from PIL import Image, ImageOps
import numpy as np
from tensorflow import keras
from django.shortcuts import redirect, render
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate, login,logout
from django.contrib.auth.decorators import login_required
from django.forms import inlineformset_factory, models
from django.contrib import messages
from django.views.decorators import gzip
from django.http import StreamingHttpResponse
import numpy as np
import joblib
from . import forms
from .models import UserImageModel

import cv2
import matplotlib.pyplot as plt
import matplotlib as mpl
mpl.rcParams['figure.figsize'] = (12, 12)
mpl.rcParams['axes.grid'] = False
import time
from  joblib import load



def home(request):
    return render(request, 'users/home.html')

@login_required(login_url='users-register')


def index(request):
    return render(request, 'app/index.html')

class RegisterView(View):
    form_class = RegisterForm
    initial = {'key': 'value'}
    template_name = 'users/register.html'

    def dispatch(self, request, *args, **kwargs):
        # will redirect to the home page if a user tries to access the register page while logged in
        if request.user.is_authenticated:
            return redirect(to='/')

        # else process dispatch as it otherwise normally would
        return super(RegisterView, self).dispatch(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        form = self.form_class(initial=self.initial)
        return render(request, self.template_name, {'form': form})

    def post(self, request, *args, **kwargs):
        form = self.form_class(request.POST)

        if form.is_valid():
            form.save()

            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}')

            return redirect(to='login')

        return render(request, self.template_name, {'form': form})


# Class based view that extends from the built in login view to add a remember me functionality

class CustomLoginView(LoginView):
    form_class = LoginForm

    def form_valid(self, form):
        remember_me = form.cleaned_data.get('remember_me')

        if not remember_me:
            # set session expiry to 0 seconds. So it will automatically close the session after the browser is closed.
            self.request.session.set_expiry(0)

            # Set session as modified to force data updates/cookie to be saved.
            self.request.session.modified = True

        # else browser session will be as long as the session cookie time "SESSION_COOKIE_AGE" defined in settings.py
        return super(CustomLoginView, self).form_valid(form)


class ResetPasswordView(SuccessMessageMixin, PasswordResetView):
    template_name = 'users/password_reset.html'
    email_template_name = 'users/password_reset_email.html'
    subject_template_name = 'users/password_reset_subject'
    success_message = "We've emailed you instructions for setting your password, " \
                      "if an account exists with the email you entered. You should receive them shortly." \
                      " If you don't receive an email, " \
                      "please make sure you've entered the address you registered with, and check your spam folder."
    success_url = reverse_lazy('users-home')


class ChangePasswordView(SuccessMessageMixin, PasswordChangeView):
    template_name = 'users/change_password.html'
    success_message = "Successfully Changed Your Password"
    success_url = reverse_lazy('users-home')


@login_required
def profile(request):
    if request.method == 'POST':
        user_form = UpdateUserForm(request.POST, instance=request.user)
        profile_form = UpdateProfileForm(request.POST, request.FILES, instance=request.user.profile)

        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Your profile is updated successfully')
            return redirect(to='users-profile')
    else:
        # Ensure that the user has a profile
        profile, created = Profile.objects.get_or_create(user=request.user)
        user_form = UpdateUserForm(instance=request.user)
        profile_form = UpdateProfileForm(instance=profile)

    return render(request, 'users/profile.html', {'user_form': user_form, 'profile_form': profile_form})




def model(request): 
    print("HI")
    if request.method == "POST":
        form = forms.UserImageForm(files=request.FILES)
        if form.is_valid():
             print('HIFORM')
             form.save()
        obj = form.instance
       

        result1 = UserImageModel.objects.latest('id')
        models = keras.models.load_model('App/MILITARY.h5')
        data = np.ndarray(shape=(1, 224, 224, 3), dtype=np.float32)
        image = Image.open("D:/2025-2026/2.DL/DL12/ITPDL12-FINAL CODING/Deploy/Project/" + str(result1)).convert("RGB")
        size = (224, 224)
        image = ImageOps.fit(image, size, Image.ANTIALIAS)
        image_array = np.asarray(image)
        normalized_image_array = (image_array.astype(np.float32) / 127.0) - 1
        data[0] = normalized_image_array
        classes = ['A10','AV8B','B1','B2','B52','C2','C17','C130','EF2000','F4','F14','F15','F16','F18','F22','F35','F117','H6','J10','J20','JAS39','JH7','Mirage2000',
                  'P3','Passenger_Aircraft','Rafale','RQ4','SR71','Su25','Su34','Su57','TB2','Tornado','Tu22M','Tu95','Tu160','U2','US2','V22','Vulcan']
        prediction = models.predict(data)
        idd = np.argmax(prediction)
        a = (classes[idd])
        if a == 'A10':
            a = 'FOUND THIS IMAGE IS A-10 Thunderbolt II'
        elif a == 'AV8B':
            a = 'FOUND THIS IMAGE IS McDonnell Douglas AV-8B Harrier II'
        elif a == 'B1':
            a = 'FOUND THIS IMAGE IS B-1 defensive electronics'
        elif a == 'B2':
            a = 'FOUND THIS IMAGE IS B-2'
        elif a == 'B52':
            a = 'FOUND THIS IMAGE IS B-52H Stratofortress'
        elif a == 'C2':
            a = 'FOUND THIS IMAGE IS C2. Source: JP 1'
        elif a == 'C17':
            a = 'FOUND THIS IMAGE IS C-17A Globemaster'
        elif a == 'C130':
            a = 'FOUND THIS IMAGE IS C-130J/J-30'
        elif a == 'EF2000':
            a = 'FOUND THIS IMAGE IS EF2000  (F-2000A)'
        elif a == 'F4':
            a = 'FOUND THIS IMAGE IS F4 Defense'
        elif a == 'F14':
            a = 'FOUND THIS IMAGE IS F-14 Tomcat'
        elif a == 'F15':
            a = 'FOUND THIS IMAGE IS F-15'
        elif a == 'F16':
            a = 'FOUND THIS IMAGE IS F-16 Fighting Falcon'
        elif a == 'F18':
            a = 'FOUND THIS IMAGE IS F/A-18'
        elif a == 'F22':
            a = 'FOUND THIS IMAGE IS F-22'
        elif a == 'F35':
            a = 'FOUND THIS IMAGE IS F-35 strengthens national security'
        elif a == 'F117':
            a = 'FOUND THIS IMAGE IS F117'
        elif a == 'H6':
            a = 'FOUND THIS IMAGE IS H6'
        elif a == 'J10':
            a = 'FOUND THIS IMAGE IS J10'
        elif a == 'J20':
            a = 'FOUND THIS IMAGE IS J20'
        elif a == 'JAS39':
            a = 'FOUND THIS IMAGE IS JAS39'
        elif a == 'JH7':
            a = 'FOUND THIS IMAGE IS JH7'
        elif a == 'Mirage2000':
            a = 'FOUND THIS IMAGE IS Mirage2000'
        elif a == 'P3':
            a = 'FOUND THIS IMAGE IS P3'
        elif a == 'Passenger_Aircraft':
            a = 'FOUND THIS IMAGE IS Passenger_Aircraft'
        elif a == 'Rafale':
            a = 'FOUND THIS IMAGE IS Rafale'
        elif a == 'RQ4':
            a = 'FOUND THIS IMAGE IS RQ4'
        elif a == 'SR71':
            a = 'FOUND THIS IMAGE IS SR71'
        elif a == 'Su25':
            a = 'FOUND THIS IMAGE IS Su25'
        elif a == 'Su34':
            a = 'FOUND THIS IMAGE IS Su34'
        elif a == 'Su57':
            a = 'FOUND THIS IMAGE IS Su57'
        elif a == 'TB2':
            a = 'FOUND THIS IMAGE IS TB2'
        elif a == 'Tornado':
            a = 'FOUND THIS IMAGE IS Tornado'
        elif a == 'Tu22M':
            a = 'FOUND THIS IMAGE IS Tu22M'
        elif a == 'Tu95':
            a = 'FOUND THIS IMAGE IS Tu95'
        elif a == 'Tu160':
            a = 'FOUND THIS IMAGE IS Tu160'
        elif a == 'U2':
            a = 'FOUND THIS IMAGE IS U2'
        elif a == 'US2':
            a = 'FOUND THIS IMAGE IS US2'
        elif a == 'V22':
            a = 'FOUND THIS IMAGE IS V22'
        elif a == 'Vulcan':
            a = 'FOUND THIS IMAGE IS Vulcan'
        else:
            a = 'WRONG INPUT'

        data = UserImageModel.objects.latest('id')
        data.label = a
        data.save()
        text_to_speech(a, delay=10)
        
        return render(request, 'app/output.html',{'form':form,'obj':obj,'predict':a})
    else:
        form = forms.UserImageForm()
    return render(request, 'app/model.html',{'form':form})







def model_db(request):
    
    models = UserImageModel.objects.all()
    return render(request, 'app/model_db.html', {'models':models})




def logout_view(request):  
    auth_logout(request)
    return redirect('/')


import pyttsx3
import time

def text_to_speech(text, delay=7):
    time.sleep(delay)
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
    

# views.py
from django.shortcuts import render
from .models import Profile

def profile_list(request):
    # Fetch all profile objects from the database
    profiles = Profile.objects.all()
    
    # Pass the profiles data to the template
    return render(request, 'app/profile_list.html', {'profiles': profiles})

def Database(request):
     models = UserImageModel.objects.all()
     return render(request, 'App/Database.html', {'models': models})



from django.shortcuts import render
from .models import Profile

def profile_list(request):
    # Fetch all profile objects from the database
    profiles = Profile.objects.all()
    
    # Pass the profiles data to the template
    return render(request, 'app/profile_list.html', {'profiles': profiles})
            
      


