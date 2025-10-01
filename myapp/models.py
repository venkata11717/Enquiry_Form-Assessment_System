
from django.db import models
from django.core.validators import FileExtensionValidator
from django.utils.html import format_html
from django.core.exceptions import ValidationError
import uuid
from django.db.models import Sum
from datetime import date

# ======= Validators =======
def validate_file_size(value):
    filesize = value.size
    if filesize > 5 * 1024 * 1024:  # 5 MB limit
        raise ValidationError("Maximum file size allowed is 5MB")
    return value

# ======= Choices =======
GENDER_CHOICES = [
    ('Male', 'Male'),
    ('Female', 'Female'),
    ('Other', 'Other'),
]

BOOLEAN_CHOICES = [
    ('Yes', 'Yes'),
    ('No', 'No'),
]

INTERNSHIP_TYPES = [
    ('Offline', 'Offline'),
    ('Online', 'Online'),
    ('Hybrid', 'Hybrid'),
]



# ======= Model =======
class InternshipForm(models.Model):
    # Personal Details
    full_name = models.CharField(max_length=100)
    email = models.EmailField()
    dob = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    address = models.TextField()
    contact_number = models.CharField(max_length=15)


    # Educational Details
    college_name = models.CharField(max_length=200)
    degree = models.CharField(max_length=100)
    department = models.CharField(max_length=100)
    year_of_passing = models.IntegerField()
    cgpa = models.FloatField()

    # Internship Info
    internship_type = models.CharField(max_length=10, choices=INTERNSHIP_TYPES)
    preferred_start_date = models.DateField()
    area_of_interest = models.TextField(help_text="Stores selected areas of interest (comma-separated)")
    skills = models.TextField()
    past_internship_details = models.TextField(blank=True)
    linkedin_profile = models.URLField(blank=True, null=True)


    # Additional Info
    how_did_you_hear = models.TextField(help_text="Stores how the applicant heard about us (comma-separated)", blank=True)

    # Uploads
    passport_photo = models.ImageField(
        upload_to='passport_photos/',
        validators=[
            FileExtensionValidator(['jpg', 'jpeg', 'png']),
            validate_file_size
        ],
        null=True,
        blank=True
    )
    bonafide = models.FileField(
        upload_to='bonafides/',
        validators=[
            FileExtensionValidator(['pdf', 'doc', 'docx']),
            validate_file_size
        ],
        null=True,
        blank=True
    )

    submitted_at = models.DateTimeField(auto_now_add=True)

    def passport_photo_tag(self):
        if self.passport_photo:
            return format_html('<img src="{}" width="80" height="80" style="object-fit: cover;" />', self.passport_photo.url)
        return "No Image"

    passport_photo_tag.short_description = "Passport Photo"  # displayed pic and name for admin

    def __str__(self):
        return self.full_name
    

# ----- Assessment -----

class Assessment(models.Model):
    ASSESSMENT_CHOICES = [
        (1, "Assessment 1"),
        (2, "Assessment 2"),
        (3, "Assessment 3"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    trainee_name = models.CharField(max_length=100)
    domain = models.CharField(max_length=100)
    assessor_name = models.CharField(max_length=100)
    assessment_date = models.DateField()
    assessment_number = models.IntegerField(choices=ASSESSMENT_CHOICES)
    topics = models.TextField()
    total_marks = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    modified_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.trainee_name} - {self.domain}" # here - Assessment {self.assessment_number}"   

    def calculate_total_marks(self):
        return self.detailed_marks.aggregate(total=Sum('total_marks'))['total'] or 0

    def calculate_max_possible_marks(self):
        return self.detailed_marks.count() * 40  # 8 skills * max 5 marks

    @property
    def percentage(self):
        total = self.calculate_total_marks()
        max_possible = self.calculate_max_possible_marks()
        if max_possible == 0:
            return 0
        return round((total / max_possible) * 100, 2) 
    def save(self, *args, **kwargs):
        self.total_marks = self.calculate_total_marks()
        super().save(*args, **kwargs)


# ----- Assessment  Marks -----

class AssessmentDetailedMarks(models.Model):
    ASSESSMENT_CHOICES = [
        (1, "Assessment 1"),
        (2, "Assessment 2"),
        (3, "Assessment 3"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    assessment = models.ForeignKey( Assessment,on_delete=models.CASCADE,related_name="detailed_marks")

    assessment_number = models.PositiveSmallIntegerField(choices=ASSESSMENT_CHOICES)

    assessment_date = models.DateField(default=date.today)

    # Section 1: Technical Skills
    technical_skills = models.PositiveSmallIntegerField(default=0)

    # Section 2: Problem-Solving
    analytical_skills = models.PositiveSmallIntegerField(default=0)
    troubleshooting = models.PositiveSmallIntegerField(default=0)

    # Section 3: Communication and Collaboration
    verbal_communication = models.PositiveSmallIntegerField(default=0)
    written_communication = models.PositiveSmallIntegerField(default=0)
    collaboration = models.PositiveSmallIntegerField(default=0)

    # Section 4: Professionalism
    time_management = models.PositiveSmallIntegerField(default=0)
    work_ethic = models.PositiveSmallIntegerField(default=0)

    # Section 5: Overall Performance
    strengths = models.TextField(blank=True, null=True)
    areas_for_improvement = models.TextField(blank=True, null=True)

    # Comments
    remarks = models.TextField(blank=True, null=True)

    total_marks = models.PositiveSmallIntegerField(default=0)


    class Meta:     # meta - unique constrain
        unique_together = ('assessment', 'assessment_number')

    def clean(self):    #clean validations
        # Ensure all marks are between 0 and 5
        skill_fields = [
            self.technical_skills,
            self.analytical_skills,
            self.troubleshooting,
            self.verbal_communication,
            self.written_communication,
            self.collaboration,
            self.time_management,
            self.work_ethic,
           # self.strengths,
           # self.areas_for_improvement,
        ]
        for marks in skill_fields:
            if marks < 0 or marks > 5:
                raise ValidationError("Each skill mark must be between 0 and 5.")

    def save(self, *args, **kwargs):
                                         # Auto-calculate total marks
        self.total_marks = (
            self.technical_skills +
            self.analytical_skills +
            self.troubleshooting +
            self.verbal_communication +
            self.written_communication +
            self.collaboration +
            self.time_management +
            self.work_ethic 
    
        )
        super().save(*args, **kwargs)
        self.assessment.total_marks = self.assessment.calculate_total_marks()
        self.assessment.save()

    def __str__(self):     
        return f"{self.assessment.trainee_name} - Assessment {self.assessment_number}"
