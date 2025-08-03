from django import forms
from .models import Meep, Profile, Comment
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

# Profile Extras Form
class ProfilePicForm(forms.ModelForm):
	profile_image = forms.ImageField(label="Profile Picture")
	profile_bio = forms.CharField(label="Profile Bio", widget=forms.Textarea(attrs={'class':'form-control', 'placeholder':'Profile Bio'}))
	homepage_link = forms.CharField(label="", widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Website Link'}))
	facebook_link = forms.CharField(label="", widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Facebook Link'}))
	instagram_link = forms.CharField(label="", widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'Instagram Link'}))
	linkedin_link = forms.CharField(label="", widget=forms.TextInput(attrs={'class':'form-control', 'placeholder':'LinkedIn Link'}))

	class Meta:
		model = Profile
		fields = ('profile_image', 'profile_bio', 'homepage_link', 'facebook_link', 'instagram_link', 'linkedin_link')

# Meep Form
class MeepForm(forms.ModelForm):
	body = forms.CharField(
		required=True,
		widget=forms.Textarea(attrs={
			"placeholder": "Enter Your Musker Meep!",
			"class": "form-control",
		}),
		label=""
	)

	class Meta:
		model = Meep
		exclude = ("user", "likes",)

# Comment Form
class CommentForm(forms.ModelForm):
	body = forms.CharField(
		required=True,
		widget=forms.Textarea(attrs={
			"placeholder": "Enter Your Comment...",
			"class": "form-control",
			"rows": 3,
		}),
		label=""
	)

	class Meta:
		model = Comment
		exclude = ("user", "meep",)

# Sign Up Form
class SignUpForm(UserCreationForm):
	email = forms.EmailField(label="", widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}))
	first_name = forms.CharField(label="", max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'}))
	last_name = forms.CharField(label="", max_length=100, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'}))

	class Meta:
		model = User
		fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
		
	def clean_password1(self):
		password1 = self.cleaned_data.get('password1')
		
		# Check password length
		if len(password1) < 8:
			raise forms.ValidationError("Password must be at least 8 characters long.")
			
		# Check if password contains at least one digit
		if not any(char.isdigit() for char in password1):
			raise forms.ValidationError("Password must contain at least one digit.")
			
		# Check if password contains at least one uppercase letter
		if not any(char.isupper() for char in password1):
			raise forms.ValidationError("Password must contain at least one uppercase letter.")
			
		# Check if password contains at least one special character
		special_characters = "!@#$%^&*()-_=+[]{}|;:'\",.<>/?`~"
		if not any(char in special_characters for char in password1):
			raise forms.ValidationError("Password must contain at least one special character.")
			
		return password1

	def __init__(self, *args, **kwargs):
		super(SignUpForm, self).__init__(*args, **kwargs)

		self.fields['username'].widget.attrs.update({
			'class': 'form-control',
			'placeholder': 'User Name'
		})
		self.fields['username'].label = ''
		self.fields['username'].help_text = '''
			<span class="form-text text-muted"><small>Required. 150 characters or fewer. Letters, digits and @/./+/-/_ only.</small></span>
		'''

		self.fields['password1'].widget.attrs.update({
			'class': 'form-control',
			'placeholder': 'Password'
		})
		self.fields['password1'].label = ''
		self.fields['password1'].help_text = '''
			<ul class="form-text text-muted small">
				<li>Your password can't be too similar to your other personal information.</li>
				<li>Must contain at least 8 characters.</li>
				<li>Must contain at least one digit (0-9).</li>
				<li>Must contain at least one uppercase letter (A-Z).</li>
				<li>Must contain at least one special character (!@#$%^&*()-_=+[]{}|;:'\",.<>/?`~).</li>
				<li>Can't be a commonly used password.</li>
				<li>Can't be entirely numeric.</li>
			</ul>
		'''

		self.fields['password2'].widget.attrs.update({
			'class': 'form-control',
			'placeholder': 'Confirm Password'
		})
		self.fields['password2'].label = ''
		self.fields['password2'].help_text = '''
			<span class="form-text text-muted"><small>Enter the same password again for verification.</small></span>
		'''
