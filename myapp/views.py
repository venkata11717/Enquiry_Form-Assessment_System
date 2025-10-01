
# Create your views here.
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from .forms import InternshipFormModelForm
from .models import InternshipForm
from django.forms import modelformset_factory
from .models import Assessment, AssessmentDetailedMarks
from .forms import AssessmentForm, AssessmentDetailedMarksForm
import pandas as pd
from django.http import HttpResponse
import openpyxl
from openpyxl.styles import Font, Alignment
from openpyxl.utils import get_column_letter
from .models import Assessment, AssessmentDetailedMarks
from io import BytesIO
from urllib.parse import unquote
from django.utils.text import slugify

# Admin checker
def is_admin(user):
    return user.is_staff or user.is_superuser

# Admin login view
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
            return redirect('login')
    return render(request, 'login.html')

# Internship enquiry form view
def internship_enquiry_view(request):
    if request.method == 'POST':
        form = InternshipFormModelForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Form submitted successfully!")
            return redirect('internship_form')
        else:
            print("Form errors:", form.errors)
            messages.error(request, "Form submission failed. Please correct the errors.")
    else:
        form = InternshipFormModelForm()

    # Define dropdown options

    area_options = [
        'Web Development', 'Mobile App Development', 'Data Science', 'UI/UX Design', 'Python',
        'Full Stack', 'DevOps', 'Networking', 'Linux', '.NET', 'MEAN', 'MERN', 'PHP', 'Laravel',
        'Drupal', 'Finance', 'HR', 'Digital Marketing', 'Business Analyst', 'Sales Analyst', 'Administration'
    ]
    hear_options = [
        'BG Employee', 'Existing Employees', 'Instagram', 'Friend', 'LinkedIn', 'Google', 'College Seminar'
    ]

# sending data  using context

    context = {
        'form': form,
        'area_options': area_options,
        'hear_options': hear_options,
    }

    return render(request, 'form.html', context)

# Delete submission view
def delete_submission(request, form_id):
    if request.method == 'POST':
        form = get_object_or_404(InternshipForm, id=form_id)
        form.delete()
        messages.success(request, "Submission deleted successfully.")
    return redirect('dashboard')

# Dashboard view
@login_required(login_url='login')
@user_passes_test(is_admin)
def dashboard_view(request):
    submissions = InternshipForm.objects.all().order_by('-id')
    return render(request, 'dashboard.html', {'submissions': submissions})
   

# 1. List All Assessments

def assessment_list(request):
    assessments = Assessment.objects.all().order_by('trainee_name', '-created_at')

    #  Step 1: Find total assessments created 

    MAX_PER_ASSESSMENT = 40
    TOTAL_ASSESSMENTS = Assessment.objects.values("assessment_number").distinct().count()
    GLOBAL_MAX_MARKS = MAX_PER_ASSESSMENT * TOTAL_ASSESSMENTS

    trainees_data = {}
    for a in assessments:
        trainee = a.trainee_name.strip().lower()
        trainee_display = a.trainee_name.strip()
        if trainee not in trainees_data:
            trainees_data[trainee] = {
                "display_name": trainee_display,
                "list": [],
                "unique_domains": set(),
                "unique_assessors": set(),
                "obtained": 0,
            }
             
        trainees_data[trainee]["list"].append(a)
        trainees_data[trainee]["unique_domains"].add(a.domain)
        trainees_data[trainee]["unique_assessors"].add(a.assessor_name)
        trainees_data[trainee]["obtained"] += a.total_marks  

    #  Step 2: Sort assessments by assessment_number & calculate overall %
    for trainee, data in trainees_data.items():
        # Sort assessments in natural order (1,2,3…)
        data["list"].sort(key=lambda x: x.assessment_number)

        if GLOBAL_MAX_MARKS > 0:
            overall_percentage = (data["obtained"] / GLOBAL_MAX_MARKS) * 100
        else:
            overall_percentage = 0
        data["overall_percentage"] = round(overall_percentage, 2)
        data["max_marks"] = GLOBAL_MAX_MARKS  

    context = {"trainees_data": trainees_data}
    return render(request, "assessment_list.html", context)

# 2. Create Assessment

def assessment_create(request):
    if request.method == "POST":
        # Save Assessment
        assessment = Assessment.objects.create(
            trainee_name=request.POST.get("trainee_name"),
            domain=request.POST.get("domain"),
            assessor_name=request.POST.get("assessor_name"),
            assessment_date=request.POST.get("assessment_date"),
            topics=request.POST.get("topics"),
            assessment_number=request.POST.get("assessment_number"),
        )

        # Collect Marks
        technical = int(request.POST.get("technical_skills", 0))
        analytical = int(request.POST.get("analytical_skills", 0))
        troubleshooting = int(request.POST.get("troubleshooting", 0))
        verbal = int(request.POST.get("verbal_communication", 0))
        written = int(request.POST.get("written_communication", 0))
        collaboration = int(request.POST.get("collaboration", 0))
        time_mgmt = int(request.POST.get("time_management", 0))
        work_ethic = int(request.POST.get("work_ethic", 0))

        # Calculate total
        total = (
            technical + analytical + troubleshooting +
            verbal + written + collaboration +
            time_mgmt + work_ethic
        )

        # Save Detailed Marks
        AssessmentDetailedMarks.objects.create(
            assessment=assessment,
            assessment_number=assessment.assessment_number,
            assessment_date=assessment.assessment_date,
            technical_skills=technical,
            analytical_skills=analytical,
            troubleshooting=troubleshooting,
            verbal_communication=verbal,
            written_communication=written,
            collaboration=collaboration,
            time_management=time_mgmt,
            work_ethic=work_ethic,
            strengths=request.POST.get("strengths"),
            areas_for_improvement=request.POST.get("areas_for_improvement"),
            remarks=request.POST.get("remarks"),
            total_marks=total,
        )

        # Recalculate Assessment total + percentage
        assessment.total_marks = assessment.calculate_total_marks()
        assessment.save()
        messages.success(request, f"Assessment for {assessment.trainee_name} saved successfully ")
        return redirect("assessment_list")
    return render(request, "assessment_entry.html")

# for edit/view button-------

def edit_assessment(request, pk):
    assessment = get_object_or_404(Assessment, pk=pk)

    # Form for personal details
    form = AssessmentForm(request.POST or None, instance=assessment)

    # Formset for marks
    MarksFormSet = modelformset_factory(
        AssessmentDetailedMarks,
        form=AssessmentDetailedMarksForm,
        extra=0,
        can_delete=False
    )
    queryset = AssessmentDetailedMarks.objects.filter(assessment=assessment)
    formset = MarksFormSet(request.POST or None, queryset=queryset)

    if request.method == "POST":
        if form.is_valid() and formset.is_valid():
            form.save()
            instances = formset.save(commit=False)
            for instance in instances:
                instance.assessment = assessment
                instance.save()
            for obj in formset.deleted_objects:
                obj.delete()

            messages.success(request, " Assessment updated successfully!")
            return redirect("assessment_list")

    return render(request, "edit_assessment.html", {
        "form": form,
        "formset": formset,
    })

# for delete button

def delete_assessment(request, pk):
    assessment = get_object_or_404(Assessment, id=pk)
    assessment.delete()
    messages.success(request, "Assessment deleted successfully.")
    return redirect("assessment_list")



# for downloading all assessments in xl format

def download_all_assessments(request):
    MAX_PER_ASSESSMENT = 40  # fixed per assessment

    # Step 1: Fetch all assessment records from database
    data = Assessment.objects.values(
        "trainee_name",
        "domain",
        "assessment_number",
        "total_marks",
        "assessor_name",
    )
  
    df = pd.DataFrame(list(data))
    if df.empty:
        return HttpResponse("No assessment data available.", content_type="text/plain")

    # Step 2: Pivot so each Assessment  becomes a column
    pivot = df.pivot_table(
        index=["trainee_name", "domain"],
        columns="assessment_number",
        values="total_marks",
        aggfunc="first"
    ).reset_index()

    # Rename columns like Assessment 1, Assessment 2...
    pivot.columns = [
        "Trainee Name" if c == "trainee_name"
        else "Domain" if c == "domain"
        else f"Assessment {c}"
        for c in pivot.columns
    ]

    # Step 3: Compute totals
    assessment_cols = [c for c in pivot.columns if c.startswith("Assessment")]

    pivot["Obtained"] = pivot[assessment_cols].sum(axis=1)

    #  Global max marks 
    TOTAL_ASSESSMENTS = len(assessment_cols)
    GLOBAL_MAX = TOTAL_ASSESSMENTS * MAX_PER_ASSESSMENT
    pivot["Max Marks"] = GLOBAL_MAX

    # Total as string "Obtained/Max"
    pivot["Total (Obtained/Max)"] = (
        pivot["Obtained"].astype(int).astype(str) + "/" + str(GLOBAL_MAX)
    )

    # Percentage based on global denominator
    pivot["Percentage"] = (
        (pivot["Obtained"] / GLOBAL_MAX) * 100
    ).round(2).astype(str) + "%"

    # Step 4: Add assessor(s) list per trainee
    assessor_map = (
        df.groupby(["trainee_name", "domain"])["assessor_name"]
        .apply(lambda x: ", ".join(sorted(set(a.strip() for a in x if a))))
        .to_dict()
    )
    # unique assessor name back into the table 
    pivot["Assessor(s)"] = pivot.apply(
        lambda row: assessor_map.get((row["Trainee Name"], row["Domain"]), ""), axis=1
    )

    # Step 5: Reorder columns nicely
    cols = ["Trainee Name", "Domain", "Assessor(s)"] + assessment_cols + ["Total (Obtained/Max)", "Percentage"]
    final_df = pivot[cols]

    # Step 6: Export to Excel
    response = HttpResponse(content_type="application/vnd.ms-excel")
    response["Content-Disposition"] = 'attachment; filename="overall_assessments.xlsx"'
    final_df.to_excel(response, index=False)
    return response


# Download single trainee assessment

def download_single_assessment(request, trainee_name):

    #  Percent-decode and normalize the incoming name
    trainee_name = unquote(trainee_name).strip()
    print("download_single_assessment: requested trainee_name:", repr(trainee_name))
    assessments = Assessment.objects.filter(trainee_name__iexact=trainee_name).order_by('assessment_date')

    if not assessments.exists():
        assessments = Assessment.objects.filter(trainee_name__icontains=trainee_name).order_by('assessment_date')

    if not assessments.exists():
        return HttpResponse("No data available for this student", status=404)

    # 4) Create workbook & sheet 
    wb = openpyxl.Workbook()
    ws = wb.active

    safe_title = f"{trainee_name} Assessments"
    safe_title = "".join(ch for ch in safe_title if ch not in r'\/:*?"<>|')[:31]
    ws.title = safe_title

    header_font = Font(bold=True)
    center_align = Alignment(horizontal="center", vertical="center")

    # Trainee info 
    ws.merge_cells("A1:N1")
    ws["A1"] = f"Trainee Name: {assessments[0].trainee_name}"
    ws["A1"].font = header_font

    ws.merge_cells("A2:N2")
    ws["A2"] = f"Domain: {assessments[0].domain}"
    ws["A2"].font = header_font

    # Headers (14 columns)
    headers = [
        "Assessment Number", "Assessment Date", "Topics",
        "Analytical Skills", "Troubleshooting", "Technical Skills",
        "Verbal Communication", "Written communication",
        "Collaboration", "Work Ethic", "Time Management",
        "Remarks", "Total Marks", "Percentage"
    ]
    ws.append(headers)
    for col in ws.iter_cols(min_row=3, max_row=3, min_col=1, max_col=len(headers)):
        for cell in col:
            cell.font = header_font
            cell.alignment = center_align

    # Data rows
    for a in assessments:
        try:
            marks = AssessmentDetailedMarks.objects.get(assessment=a)
            marks_list = [
                marks.analytical_skills,
                marks.troubleshooting,
                marks.technical_skills,
                marks.verbal_communication,
                marks.written_communication,
                marks.collaboration,
                marks.work_ethic,
                marks.time_management,
            ]
            # ensure numeric values 
            marks_list = [m if (m is not None) else 0 for m in marks_list]
            total = sum(marks_list)
            percentage = round((total / 40) * 100, 2) if total is not None else ''
            row = [
                a.assessment_number,
                a.assessment_date.strftime("%Y-%m-%d") if a.assessment_date else '',
                a.topics or '',
                *marks_list,
                marks.remarks or '',
                total,
                f"{percentage}%" if percentage != '' else '',
            ]
        except AssessmentDetailedMarks.DoesNotExist:
            row = [
                a.assessment_number,
                a.assessment_date.strftime("%Y-%m-%d") if a.assessment_date else '',
                a.topics or '',
                '', '', '', '', '', '', '', '',
                '', '', ''
            ]
        ws.append(row)

    # Auto-adjust column widths based on content 
    for column_cells in ws.columns:
        max_length = 0
        for cell in column_cells:
            try:
                if cell.value is not None:
                    l = len(str(cell.value))
                    if l > max_length:
                        max_length = l
            except Exception:
                pass
        col_letter = get_column_letter(column_cells[0].column)
        adjusted = max_length + 2
        ws.column_dimensions[col_letter].width = min(adjusted, 80)

    # Save to BytesIO and return response
    buffer = BytesIO()  # creates an in memeory binary files
    wb.save(buffer)
    buffer.seek(0)

    # slugify the trainee name - 
    slug = slugify(trainee_name) or "trainee"
    filename = f"{slug[:50]}_assessment_details.xlsx"

    response = HttpResponse(
        buffer,                # temporary storage
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
