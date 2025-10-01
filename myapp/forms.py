from django import forms
from .models import InternshipForm

class InternshipFormModelForm(forms.ModelForm):
    area_of_interest = forms.MultipleChoiceField(
        choices=[
            ('Web Development', 'Web Development'),
            ('Mobile App Development', 'Mobile App Development'),
            ('Data Science', 'Data Science'),
            ('UI/UX Design', 'UI/UX Design'),
            ('Python', 'Python'),
            ('Full Stack', 'Full Stack'),
            ('DevOps', 'DevOps'),
            ('Networking', 'Networking'),
            ('Linux', 'Linux'),
            ('.NET', '.NET'),
            ('MEAN', 'MEAN'),
            ('MERN', 'MERN'),
            ('PHP', 'PHP'),
            ('Laravel', 'Laravel'),
            ('Drupal', 'Drupal'),
            ('Finance', 'Finance'),
            ('HR', 'HR'),
            ('Digital Marketing', 'Digital Marketing'),
            ('Business Analyst', 'Business Analyst'),
            ('Sales Analyst', 'Sales Analyst'),
            ('Administration', 'Administration'),
        ],
        widget=forms.SelectMultiple(attrs={
            'class': 'form-control',
            'size': 10
        }),
        required=True
    )

    how_did_you_hear = forms.ChoiceField(
        choices=[
            ('', '---select-----'),
            ('BG Employee', 'BG Employee'),
            ('From Google Reviews', 'From Google Reviews'),
            ('Friends', 'Friends'),
            ('Through Social Media', 'Through Social Media'),
            ('Relation', 'Relation'),
            ('Existing Employees', 'Existing Employees')
        ],
        widget=forms.Select(attrs={'class': 'form-control'}),
        required=True
    )

    class Meta:
        model = InternshipForm
        fields = '__all__'
        widgets = {
            'dob': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'preferred_start_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'address': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'college_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter College Name'}),
            'contact_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Enter Contact Number'}),
            'skills': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'past_internship_details': forms.Textarea(attrs={'rows': 2, 'class': 'form-control'}),
            'passport_photo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'bonafide': forms.ClearableFileInput(attrs={'class': 'form-control'}),

        }


        
# assesment---

from django import forms
from .models import Assessment, AssessmentDetailedMarks

class AssessmentForm(forms.ModelForm):
    class Meta:
        model = Assessment
        fields = ['trainee_name', 'domain', 'assessor_name', 'assessment_date', 'assessment_number', 'topics']

class AssessmentDetailedMarksForm(forms.ModelForm):
    class Meta:
        model = AssessmentDetailedMarks
        exclude = [ 'total_marks']  # total is auto-calculated
        
