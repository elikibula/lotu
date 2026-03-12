from django.views.generic import ListView, DetailView
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Count, Q, Avg, Max, Min, F
from django.http import JsonResponse, HttpResponse
from datetime import date, timedelta
from .models import (
    AttendanceSession, AttendanceRecord, VisitorRecord,
    Lewenilotu, Valenilotu,  Matasiga, MatasigaLevu,
    Veitokani, TutuVakalotu, Gender, TaviVakalotu, Veikaeyaco, Tabacakacaka,
)
from .utils.attendance_export import generate_attendance_pdf, generate_attendance_excel
from django.db.models.functions import ExtractMonth, ExtractYear
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib.auth.mixins import LoginRequiredMixin
from calendar import month_name
from datahub import models
from django.views import View
from datahub.utils.member_export import generate_members_pdf, generate_members_excel
import calendar



class ExportMembersView(LoginRequiredMixin, View):
    """Export members to PDF or Excel"""
    login_url = '/accounts/login/'

    def get(self, request, pk):
        church = get_object_or_404(Valenilotu, pk=pk)
        export_format = request.GET.get('format', 'pdf')
        table_type = request.GET.get('type', 'personal')

        # Get members based on table type
        if table_type == 'personal':
            members = church.members.select_related('valenilotu', 'matasiga', 'mata_i_soqosoqo').order_by('yaca_ni_vavakoso')
            table_name = "Personal Information"
        elif table_type == 'veitokani':
            members = church.members.exclude(mata_i_soqosoqo__isnull=True).select_related('mata_i_soqosoqo').order_by('mata_i_soqosoqo__veitokani', 'yaca_ni_vavakoso')
            table_name = "Veitokani Members"
        elif table_type == 'tutu':
            members = church.members.exclude(tutu_vakalotu='').exclude(tutu_vakalotu__isnull=True).order_by('tutu_vakalotu', 'yaca_ni_vavakoso')
            table_name = "Tutu Vakalotu"
        elif table_type == 'matasiga':
            members = church.members.exclude(matasiga__isnull=True, matasiga_levu__isnull=True).select_related('matasiga', 'matasiga_levu').order_by('matasiga__matasiga', 'yaca_ni_vavakoso')
            table_name = "Matasiga Members"
        elif table_type == 'veisiko':
            members = church.members.exclude(veisiko='').exclude(veisiko__isnull=True).order_by('veisiko', 'yaca_ni_vavakoso')
            table_name = "Veisiko (Pastoral Care)"
        else:
            members = church.members.all()
            table_name = "All Members"

        # Generate export
        if export_format == 'pdf':
            buffer = generate_members_pdf(church, members, table_name)
            response = HttpResponse(buffer, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{church.slug}_{table_type}_members.pdf"'
        else:  # excel
            buffer = generate_members_excel(church, members, table_name)
            response = HttpResponse(buffer, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
            response['Content-Disposition'] = f'attachment; filename="{church.slug}_{table_type}_members.xlsx"'

        return response


class ValenilotuListView(ListView):
    model = Valenilotu
    template_name = 'datahub/valenilotu_list.html'
    context_object_name = 'valenilotu_list'
    ordering = ['valenilotu']

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Get the first Tabacakacaka
        context['tabacakacaka'] = Tabacakacaka.objects.first()

        return context


class ValenilotuDetailView(DetailView):
    model = Valenilotu
    template_name = 'datahub/valenilotu_detail.html'
    context_object_name = 'church'
    slug_field = 'slug'
    slug_url_kwarg = 'slug'
    login_url = '/accounts/login/'  # Redirect to login if not authenticated

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        church = self.object
        today = date.today()

        # ══════════════════════════════════════════════════════════════
        # BASIC MEMBER STATISTICS
        # ══════════════════════════════════════════════════════════════

        # Total members in this church
        total_members = church.members.count()

        # Gender breakdown
        male_count = church.members.filter(tagane_se_yalewa=Gender.TAGANE).count()
        female_count = church.members.filter(tagane_se_yalewa=Gender.YALEWA).count()

        # Tutu Vakalotu breakdown
        siga_dina_count = church.members.filter(tutu_vakalotu=TutuVakalotu.SIGA_DINA).count()
        siga_tuberi_count = church.members.filter(tutu_vakalotu=TutuVakalotu.SIGA_TUBERI).count()

        # ══════════════════════════════════════════════════════════════
        # TAVI VAKALOTU (MEMBERSHIP STATUS) BREAKDOWN
        # ══════════════════════════════════════════════════════════════

        tavi_vakalotu_stats = {
            'talatala_vakacegu': church.members.filter(tavi_vakalotu=TaviVakalotu.TALATALA_VAKACEGU).count(),
            'talatala_yaco': church.members.filter(tavi_vakalotu=TaviVakalotu.TALATA_YACO).count(),
            'talatala_vakatovolei': church.members.filter(tavi_vakalotu=TaviVakalotu.TALATALA_VAKATOVOLEI).count(),
            'vakatawa_vakacegu': church.members.filter(tavi_vakalotu=TaviVakalotu.VAKATAWA_VAKACEGU).count(),
            'vakatawa_yaco': church.members.filter(tavi_vakalotu=TaviVakalotu.VAKATAWA_YACO).count(),
            'vakatawa_cavuti': church.members.filter(tavi_vakalotu=TaviVakalotu.VAKATAWA_CAVUTI).count(),
            'vakatawa_vakatovolei': church.members.filter(tavi_vakalotu=TaviVakalotu.VAKATAWA_VAKATOVOLEI).count(),
            'dauvunau_vakacegu': church.members.filter(tavi_vakalotu=TaviVakalotu.DAUVUNAU_VAKACEGU).count(),
            'dauvunau_yaco': church.members.filter(tavi_vakalotu=TaviVakalotu.DAUVUNAU_YACO).count(),
            'dauvunau_vakatovolei': church.members.filter(tavi_vakalotu=TaviVakalotu.DAUVUNAU_VAKATOVOLEI).count(),
            'daucaka_masumasu': church.members.filter(tavi_vakalotu=TaviVakalotu.DAUCAKA_MASUMASU).count(),
            'leweni_vavakoso': church.members.filter(tavi_vakalotu=TaviVakalotu.LEWENI_VAVAKOSO).count(),
        }

        # Calculate category totals
        talatala_total = (
            tavi_vakalotu_stats['talatala_vakacegu'] +
            tavi_vakalotu_stats['talatala_yaco'] +
            tavi_vakalotu_stats['talatala_vakatovolei']
        )

        vakatawa_total = (
            tavi_vakalotu_stats['vakatawa_vakacegu'] +
            tavi_vakalotu_stats['vakatawa_yaco'] +
            tavi_vakalotu_stats['vakatawa_cavuti'] +
            tavi_vakalotu_stats['vakatawa_vakatovolei']
        )

        dauvunau_total = (
            tavi_vakalotu_stats['dauvunau_vakacegu'] +
            tavi_vakalotu_stats['dauvunau_yaco'] +
            tavi_vakalotu_stats['dauvunau_vakatovolei']
        )

        # ══════════════════════════════════════════════════════════════
        # AGE DISTRIBUTION
        # ══════════════════════════════════════════════════════════════

        children_count = church.members.filter(
            date_of_birth__gte=today - timedelta(days=365*18)
        ).count()

        youth_count = church.members.filter(
            date_of_birth__lt=today - timedelta(days=365*18),
            date_of_birth__gte=today - timedelta(days=365*35)
        ).count()

        adults_count = church.members.filter(
            date_of_birth__lt=today - timedelta(days=365*35)
        ).count()

        # ══════════════════════════════════════════════════════════════
        # BAPTISM & MARRIAGE
        # ══════════════════════════════════════════════════════════════

        baptized_count = church.members.filter(papitaiso='io').count()
        married_count = church.members.filter(vakamau='io').count()

        # Unbaptized adults (18+)
        eighteen_years_ago = today.replace(year=today.year - 18)
        unbaptized_adults_count = church.members.filter(
            Q(papitaiso='sega') | Q(papitaiso='') | Q(papitaiso__isnull=True),
            date_of_birth__lte=eighteen_years_ago
        ).count()

        # ══════════════════════════════════════════════════════════════
        # SIGA DINA ELIGIBILITY
        # ══════════════════════════════════════════════════════════════

        twelve_years_ago = today.replace(year=today.year - 12)
        eligible_for_siga_dina = church.members.filter(
            date_of_birth__lte=twelve_years_ago,
            tutu_vakalotu=TutuVakalotu.SIGA_TUBERI
        ).count()

         # ══════════════════════════════════════════════════════════════
        # MINISTRY PARTICIPATION
        # ══════════════════════════════════════════════════════════════

        # Department sizes
        wilivola_members = church.members.filter(
            mata_i_soqosoqo__veitokani__icontains='Sunday School'
        ).count()

        myf_members = church.members.filter(
            mata_i_soqosoqo__veitokani__icontains='MYF'
        ).exclude(
            mata_i_soqosoqo__veitokani__icontains='Junior'
        ).count()

        jmyf_members = church.members.filter(
            mata_i_soqosoqo__veitokani__icontains='Junior'
        ).count()

        turaga_members = church.members.filter(
            mata_i_soqosoqo__veitokani='Soqosoqo ni Turaga'
        ).count()

        marama_members = church.members.filter(
            mata_i_soqosoqo__veitokani='Soqosoqo ni Marama'
        ).count()


        # ══════════════════════════════════════════════════════════════
        # MATASIGA & VEITOKANI
        # ══════════════════════════════════════════════════════════════

        # Matasiga in this church
        matasiga_list = church.matasiga_set.annotate(
            member_count=Count('members')
        ).order_by('-member_count')

        # Matasiga Levu in this church
        matasiga_levu_list = church.matasigalevu_set.annotate(
            member_count=Count('members')
        ).order_by('-member_count')

        # Veitokani in this church
        veitokani_list = church.veitokani_set.annotate(
            member_count=Count('members')
        ).order_by('-member_count')

        # ══════════════════════════════════════════════════════════════
        # ATTENDANCE STATISTICS
        # ══════════════════════════════════════════════════════════════

        # Recent attendance (last 30 days)
        thirty_days_ago = today - timedelta(days=30)
        recent_sessions = AttendanceSession.objects.filter(
            valenilotu=church,
            date__gte=thirty_days_ago
        ).annotate(
            attendance_count=Count('attendance_records')
        ).order_by('-date')[:5]

        # Average monthly attendance
        current_month_start = today.replace(day=1)
        monthly_sessions = AttendanceSession.objects.filter(
            valenilotu=church,
            date__gte=current_month_start
        ).annotate(
            attendance_count=Count('attendance_records')
        )

        avg_monthly_attendance = 0
        if monthly_sessions.exists():
            total_att = sum(s.attendance_count for s in monthly_sessions)
            avg_monthly_attendance = total_att / monthly_sessions.count()

        # ══════════════════════════════════════════════════════════════
        # ENGAGEMENT METRICS
        # ══════════════════════════════════════════════════════════════

        # Members not in any Veitokani
        members_no_veitokani_count = church.members.filter(
            mata_i_soqosoqo__isnull=True
        ).count()

        # Members not in any Matasiga
        members_no_matasiga_count = church.members.filter(
            matasiga__isnull=True
        ).count()

        # Members with no role
        members_no_role_count = church.members.filter(
            Q(tavi_vakalotu='') | Q(tavi_vakalotu__isnull=True)
        ).count()

        # ══════════════════════════════════════════════════════════════
        # RECENT MEMBERS & BIRTHDAYS
        # ══════════════════════════════════════════════════════════════

       # Recently added members
        recent_members = church.members.order_by('-created_at')[:5]

        # Upcoming birthdays (next 30 days)
        upcoming_birthdays = []
        today = date.today()

        members_with_dob = church.members.filter(date_of_birth__isnull=False)

        for member in members_with_dob:
            dob = member.date_of_birth

            year = today.year

            # ---- Safe birthday calculation (handles Feb 29) ----
            day = min(dob.day, calendar.monthrange(year, dob.month)[1])
            next_birthday = date(year, dob.month, day)

            # If birthday already passed this year, move to next year
            if next_birthday < today:
                year += 1
                day = min(dob.day, calendar.monthrange(year, dob.month)[1])
                next_birthday = date(year, dob.month, day)

            days_until = (next_birthday - today).days

            if 0 <= days_until <= 30:
                upcoming_birthdays.append({
                    'member': member,
                    'date': next_birthday,
                    'days_until': days_until,
                    'age': next_birthday.year - dob.year
                })

        # Sort by nearest birthday
        upcoming_birthdays.sort(key=lambda x: x['days_until'])

        # Limit to 10 results
        upcoming_birthdays = upcoming_birthdays[:10]

         # ══════════════════════════════════════════════════════════════
        # PAGINATED MEMBER LISTS
        # ══════════════════════════════════════════════════════════════

        # 1. Personal Info Table (All Members)
        all_members_list = church.members.select_related(
            'valenilotu', 'matasiga', 'mata_i_soqosoqo'
        ).order_by('yaca_ni_vavakoso')

        personal_page = self.request.GET.get('personal_page', 1)
        personal_paginator = Paginator(all_members_list, 15)
        try:
            all_members = personal_paginator.page(personal_page)
        except PageNotAnInteger:
            all_members = personal_paginator.page(1)
        except EmptyPage:
            all_members = personal_paginator.page(personal_paginator.num_pages)

        # 2. Veitokani Table
        veitokani_members_list = church.members.exclude(
            mata_i_soqosoqo__isnull=True
        ).select_related(
            'mata_i_soqosoqo', 'valenilotu'
        ).order_by('mata_i_soqosoqo__veitokani', 'yaca_ni_vavakoso')

        veitokani_page = self.request.GET.get('veitokani_page', 1)
        veitokani_paginator = Paginator(veitokani_members_list, 15)
        try:
            veitokani_members = veitokani_paginator.page(veitokani_page)
        except PageNotAnInteger:
            veitokani_members = veitokani_paginator.page(1)
        except EmptyPage:
            veitokani_members = veitokani_paginator.page(veitokani_paginator.num_pages)

        # 3. Tutu Vakalotu Table
        tutu_vakalotu_list = church.members.exclude(
            Q(tutu_vakalotu='') | Q(tutu_vakalotu__isnull=True)
        ).select_related('valenilotu').order_by('tutu_vakalotu', 'yaca_ni_vavakoso')

        tutu_page = self.request.GET.get('tutu_page', 1)
        tutu_paginator = Paginator(tutu_vakalotu_list, 15)
        try:
            tutu_vakalotu_members = tutu_paginator.page(tutu_page)
        except PageNotAnInteger:
            tutu_vakalotu_members = tutu_paginator.page(1)
        except EmptyPage:
            tutu_vakalotu_members = tutu_paginator.page(tutu_paginator.num_pages)

        # 4. Matasiga & Matasiga Levu Table
        matasiga_members_list = church.members.exclude(
            Q(matasiga__isnull=True) & Q(matasiga_levu__isnull=True)
        ).select_related(
            'matasiga', 'matasiga_levu', 'valenilotu'
        ).order_by('matasiga__matasiga', 'yaca_ni_vavakoso')

        matasiga_page = self.request.GET.get('matasiga_page', 1)
        matasiga_paginator = Paginator(matasiga_members_list, 15)
        try:
            matasiga_members = matasiga_paginator.page(matasiga_page)
        except PageNotAnInteger:
            matasiga_members = matasiga_paginator.page(1)
        except EmptyPage:
            matasiga_members = matasiga_paginator.page(matasiga_paginator.num_pages)

        # 5. Veisiko Table (Pastoral Care)
        veisiko_members_list = church.members.exclude(
            Q(veisiko='') | Q(veisiko__isnull=True)
        ).select_related('valenilotu').order_by('veisiko', 'yaca_ni_vavakoso')

        veisiko_page = self.request.GET.get('veisiko_page', 1)
        veisiko_paginator = Paginator(veisiko_members_list, 15)
        try:
            veisiko_members = veisiko_paginator.page(veisiko_page)
        except PageNotAnInteger:
            veisiko_members = veisiko_paginator.page(1)
        except EmptyPage:
            veisiko_members = veisiko_paginator.page(veisiko_paginator.num_pages)

        # ══════════════════════════════════════════════════════════════
        # ADD ALL TO CONTEXT
        # ══════════════════════════════════════════════════════════════

        context.update({
            # Basic stats
            'total_members': total_members,
            'male_count': male_count,
            'female_count': female_count,
            'siga_dina_count': siga_dina_count,
            'siga_tuberi_count': siga_tuberi_count,

            # Tavi Vakalotu
            'tavi_vakalotu_stats': tavi_vakalotu_stats,
            'talatala_total': talatala_total,
            'vakatawa_total': vakatawa_total,
            'dauvunau_total': dauvunau_total,

            # Age distribution
            'children_count': children_count,
            'youth_count': youth_count,
            'adults_count': adults_count,

            # Baptism & Marriage
            'baptized_count': baptized_count,
            'married_count': married_count,
            'unbaptized_adults_count': unbaptized_adults_count,

            # Siga Dina
            'eligible_for_siga_dina': eligible_for_siga_dina,

            # Ministry participation
            'wilivola_members': wilivola_members,
            'myf_members': myf_members,
            'jmyf_members': jmyf_members,
            'turaga_members': turaga_members,
            'marama_members': marama_members,

            # Organizations
            'matasiga_list': matasiga_list,
            'matasiga_levu_list': matasiga_levu_list,
            'veitokani_list': veitokani_list,

            # Attendance
            'recent_sessions': recent_sessions,
            'avg_monthly_attendance': round(avg_monthly_attendance, 1),

            # Engagement
            'members_no_veitokani_count': members_no_veitokani_count,
            'members_no_matasiga_count': members_no_matasiga_count,
            'members_no_role_count': members_no_role_count,

            # Recent activity
            'recent_members': recent_members,
            'upcoming_birthdays': upcoming_birthdays,

            # Paginated Member Lists
            'all_members': all_members,
            'all_members_count': all_members_list.count(),
            'veitokani_members': veitokani_members,
            'veitokani_members_count': veitokani_members_list.count(),
            'tutu_vakalotu_members': tutu_vakalotu_members,
            'tutu_vakalotu_members_count': tutu_vakalotu_list.count(),
            'matasiga_members': matasiga_members,
            'matasiga_members_count': matasiga_members_list.count(),
            'veisiko_members': veisiko_members,
            'veisiko_members_count': veisiko_members_list.count(),
        })

        return context



# ATTENDANCE DASHBOARD

@login_required
def attendance_dashboard(request):
    """Main attendance dashboard"""
    # Get recent sessions
    recent_sessions = AttendanceSession.objects.all().order_by('-date')[:10]

    # Get stats for current month
    today = date.today()
    current_month_start = today.replace(day=1)

    monthly_stats = AttendanceSession.objects.filter(
        date__gte=current_month_start
    ).aggregate(
        total_sessions=Count('id'),
        total_attendance=Count('attendance_records')
    )

    context = {
        'recent_sessions': recent_sessions,
        'monthly_stats': monthly_stats,
    }

    return render(request, 'datahub/dashboard.html', context)


@login_required
def attendance_create(request):
    """Create new attendance session"""

    if request.method == 'POST':
        valenilotu_id = request.POST.get('valenilotu')
        service_type = request.POST.get('service_type')
        session_date = request.POST.get('date')
        time_start = request.POST.get('time_start')
        time_end = request.POST.get('time_end')
        notes = request.POST.get('notes', '')

        # Create session
        session = AttendanceSession.objects.create(
            valenilotu_id=valenilotu_id,
            service_type=service_type,
            date=session_date,
            time_start=time_start if time_start else None,
            time_end=time_end if time_end else None,
            notes=notes,
            recorded_by=request.user
        )

        messages.success(request, 'Attendance session created successfully!')
        return redirect('datahub:attendance_take', session_id=session.pk)

    # GET request
    churches = Valenilotu.objects.all().order_by('valenilotu')
    service_types = AttendanceSession.SERVICE_TYPE_CHOICES

    context = {
        'churches': churches,
        'service_types': service_types,
        'today': date.today(),
    }

    return render(request, 'datahub/create.html', context)


@login_required
def attendance_take(request, session_id):
    """Take attendance for a session"""
    session = get_object_or_404(AttendanceSession, pk=session_id)

    if request.method == 'POST':
        # Get selected member IDs
        member_ids = request.POST.getlist('members')

        # Get visitor data
        visitor_names = request.POST.getlist('visitor_name[]')
        visitor_phones = request.POST.getlist('visitor_phone[]')
        visitor_addresses = request.POST.getlist('visitor_address[]')
        visitor_notes = request.POST.getlist('visitor_notes[]')

        # Clear existing attendance
        session.attendance_records.all().delete()
        session.visitor_records.all().delete()

        # Create attendance records
        for member_id in member_ids:
            AttendanceRecord.objects.create(
                session=session,
                member_id=member_id
            )

        # Create visitor records
        for i, name in enumerate(visitor_names):
            if name.strip():  # Only create if name is not empty
                VisitorRecord.objects.create(
                    session=session,
                    name=name,
                    phone=visitor_phones[i] if i < len(visitor_phones) else '',
                    address=visitor_addresses[i] if i < len(visitor_addresses) else '',
                    notes=visitor_notes[i] if i < len(visitor_notes) else '',
                )

        messages.success(
            request,
            f'Attendance saved: {len(member_ids)} members, {len([n for n in visitor_names if n.strip()])} visitors'
        )
        return redirect('datahub:attendance_detail', session_id=session.pk)

    # GET request
    members = Lewenilotu.objects.filter(
        valenilotu=session.valenilotu
    ).order_by('yaca_ni_vavakoso')

    # Get already marked attendance
    present_member_ids = set(
        session.attendance_records.values_list('member_id', flat=True)
    )

    context = {
        'session': session,
        'members': members,
        'present_member_ids': present_member_ids,
    }

    return render(request, 'datahub/take.html', context)


@login_required
def attendance_detail(request, session_id):
    """View attendance session details"""
    session = get_object_or_404(AttendanceSession, pk=session_id)

    attendance_records = session.attendance_records.select_related('member').order_by('member__yaca_ni_vavakoso')
    visitor_records = session.visitor_records.all()

    context = {
        'session': session,
        'attendance_records': attendance_records,
        'visitor_records': visitor_records,
    }

    return render(request, 'datahub/detail.html', context)


# ATTENDANCE REPORT

@login_required
def attendance_reports(request):
    """Attendance reports and analytics"""

    # Check for export requests
    export_format = request.GET.get('export')

    # Get filter parameters
    valenilotu_id = request.GET.get('valenilotu', '')
    service_type = request.GET.get('service_type', '')
    date_from = request.GET.get('date_from', '')
    date_to = request.GET.get('date_to', '')

    # Base queryset
    sessions = AttendanceSession.objects.all()

    # Apply filters only if they have values
    if valenilotu_id:
        sessions = sessions.filter(valenilotu_id=valenilotu_id)
    if service_type:
        sessions = sessions.filter(service_type=service_type)
    if date_from:
        sessions = sessions.filter(date__gte=date_from)
    if date_to:
        sessions = sessions.filter(date__lte=date_to)

    # Get sessions with stats
    sessions = sessions.annotate(
        attendance_count=Count('attendance_records'),
        visitor_count=Count('visitor_records')
    ).order_by('-date')

    # Handle exports
    if export_format == 'pdf':
        filters = {
            'valenilotu': valenilotu_id if valenilotu_id else None,
            'service_type': service_type if service_type else None,
            'date_from': date_from if date_from else None,
            'date_to': date_to if date_to else None,
            'service_choices': AttendanceSession.SERVICE_TYPE_CHOICES
        }

        try:
            pdf_buffer = generate_attendance_pdf(sessions, filters)

            response = HttpResponse(pdf_buffer, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="attendance_report_{date.today()}.pdf"'
            return response
        except Exception as e:
            messages.error(request, f'Error generating PDF: {str(e)}')
            return redirect('datahub:attendance_reports')

    if export_format == 'excel':
        filters = {
            'valenilotu': valenilotu_id if valenilotu_id else None,
            'service_type': service_type if service_type else None,
            'date_from': date_from if date_from else None,
            'date_to': date_to if date_to else None,
        }

        try:
            excel_buffer = generate_attendance_excel(sessions, filters)

            response = HttpResponse(
                excel_buffer,
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="attendance_report_{date.today()}.xlsx"'
            return response
        except Exception as e:
            messages.error(request, f'Error generating Excel: {str(e)}')
            return redirect('datahub:attendance_reports')

    # Calculate totals
    total_sessions = sessions.count()
    total_attendance = sum(s.attendance_count for s in sessions)
    total_visitors = sum(s.visitor_count for s in sessions)
    avg_attendance = total_attendance / total_sessions if total_sessions > 0 else 0

    # Get all churches for filter
    churches = Valenilotu.objects.all().order_by('valenilotu')
    service_types = AttendanceSession.SERVICE_TYPE_CHOICES

    context = {
        'sessions': sessions,
        'churches': churches,
        'service_types': service_types,
        'total_sessions': total_sessions,
        'total_attendance': total_attendance,
        'total_visitors': total_visitors,
        'avg_attendance': round(avg_attendance, 1),
        'filters': {
            'valenilotu': valenilotu_id,
            'service_type': service_type,
            'date_from': date_from,
            'date_to': date_to,
        }
    }

    return render(request, 'datahub/reports.html', context)


@login_required
def get_members_ajax(request, valenilotu_id):
    """AJAX endpoint to get members for a church"""
    members = Lewenilotu.objects.filter(
        valenilotu_id=valenilotu_id
    ).order_by('yaca_ni_vavakoso').values(
        'id',
        'yaca_ni_vavakoso',
        'yaca_ni_vuvale',
        'tutu_vakalotu',
        'date_of_birth'
    )

    # Calculate age for each member
    from datetime import date
    members_list = list(members)
    for member in members_list:
        if member['date_of_birth']:
            today = date.today()
            born = member['date_of_birth']
            age = today.year - born.year - ((today.month, today.day) < (born.month, born.day))
            member['age'] = age
        else:
            member['age'] = None
        # Remove date_of_birth from response
        del member['date_of_birth']

    return JsonResponse(members_list, safe=False)


## MAIN DASHBOARD

@login_required
def main_dashboard(request):
    """Enhanced main analytics dashboard for the entire datahub"""

    today = date.today()
    current_month_start = today.replace(day=1)
    last_month_start = (current_month_start - timedelta(days=1)).replace(day=1)
    current_year_start = today.replace(month=1, day=1)

    # ══════════════════════════════════════════════════════════════
    # MEMBER STATISTICS
    # ══════════════════════════════════════════════════════════════

    # Gender breakdown
    male_count = Lewenilotu.objects.filter(tagane_se_yalewa=Gender.TAGANE).count()
    female_count = Lewenilotu.objects.filter(tagane_se_yalewa=Gender.YALEWA).count()

    # Tutu Vakalotu breakdown
    siga_dina_count = Lewenilotu.objects.filter(tutu_vakalotu=TutuVakalotu.SIGA_DINA).count()
    siga_tuberi_count = Lewenilotu.objects.filter(tutu_vakalotu=TutuVakalotu.SIGA_TUBERI).count()

    # ══════════════════════════════════════════════════════════════
    # TAVI VAKALOTU (MEMBERSHIP STATUS) BREAKDOWN
    # ══════════════════════════════════════════════════════════════

    tavi_vakalotu_stats = {
        'talatala_vakacegu': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.TALATALA_VAKACEGU).count(),
        'talatala_yaco': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.TALATA_YACO).count(),
        'talatala_vakatovolei': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.TALATALA_VAKATOVOLEI).count(),
        'vakatawa_vakacegu': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.VAKATAWA_VAKACEGU).count(),
        'vakatawa_yaco': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.VAKATAWA_YACO).count(),
        'vakatawa_cavuti': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.VAKATAWA_CAVUTI).count(),
        'vakatawa_vakatovolei': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.VAKATAWA_VAKATOVOLEI).count(),
        'dauvunau_vakacegu': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.DAUVUNAU_VAKACEGU).count(),
        'dauvunau_yaco': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.DAUVUNAU_YACO).count(),
        'dauvunau_vakatovolei': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.DAUVUNAU_VAKATOVOLEI).count(),
        'daucaka_masumasu': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.DAUCAKA_MASUMASU).count(),
        'leweni_vavakoso': Lewenilotu.objects.filter(tavi_vakalotu=TaviVakalotu.LEWENI_VAVAKOSO).count(),
    }

    # Calculate category totals
    talatala_total = (
        tavi_vakalotu_stats['talatala_vakacegu'] +
        tavi_vakalotu_stats['talatala_yaco'] +
        tavi_vakalotu_stats['talatala_vakatovolei']
    )

    vakatawa_total = (
        tavi_vakalotu_stats['vakatawa_vakacegu'] +
        tavi_vakalotu_stats['vakatawa_yaco'] +
        tavi_vakalotu_stats['vakatawa_cavuti'] +
        tavi_vakalotu_stats['vakatawa_vakatovolei']
    )

    dauvunau_total = (
        tavi_vakalotu_stats['dauvunau_vakacegu'] +
        tavi_vakalotu_stats['dauvunau_yaco'] +
        tavi_vakalotu_stats['dauvunau_vakatovolei']
    )

    # Age groups
    children_count = Lewenilotu.objects.filter(
        date_of_birth__gte=today - timedelta(days=365*18)
    ).count()
    youth_count = Lewenilotu.objects.filter(
        date_of_birth__lt=today - timedelta(days=365*18),
        date_of_birth__gte=today - timedelta(days=365*35)
    ).count()
    adults_count = Lewenilotu.objects.filter(
        date_of_birth__lt=today - timedelta(days=365*35)
    ).count()

    # Baptism & Marriage stats
    baptized_count = Lewenilotu.objects.filter(papitaiso='io').count()
    married_count = Lewenilotu.objects.filter(vakamau='io').count()

    # ══════════════════════════════════════════════════════════════
    # MEMBERSHIP GROWTH TRENDS
    # ══════════════════════════════════════════════════════════════

    # Members added this month
    new_members_this_month = Lewenilotu.objects.filter(
        created_at__gte=current_month_start
    ).count()

    # Members added last month
    new_members_last_month = Lewenilotu.objects.filter(
        created_at__gte=last_month_start,
        created_at__lt=current_month_start
    ).count()

    # Growth rate calculation
    if new_members_last_month > 0:
        growth_rate = ((new_members_this_month - new_members_last_month) / new_members_last_month) * 100
    else:
        growth_rate = 100 if new_members_this_month > 0 else 0

    # Members added this year
    new_members_this_year = Lewenilotu.objects.filter(
        created_at__gte=current_year_start
    ).count()

    # ══════════════════════════════════════════════════════════════
    # BAPTISM & MARRIAGE ANALYTICS
    # ══════════════════════════════════════════════════════════════

    # Unbaptized members (adults - 18+)
    eighteen_years_ago = today.replace(year=today.year - 18)
    unbaptized_adults_list = Lewenilotu.objects.filter(
        Q(papitaiso='sega') | Q(papitaiso='') | Q(papitaiso__isnull=True),
        date_of_birth__lte=eighteen_years_ago
    ).select_related('valenilotu').order_by('valenilotu', 'yaca_ni_vavakoso')

    # Pagination for unbaptized adults
    unbaptized_page = request.GET.get('unbaptized_page', 1)
    unbaptized_paginator = Paginator(unbaptized_adults_list, 10)
    try:
        unbaptized_adults = unbaptized_paginator.page(unbaptized_page)
    except PageNotAnInteger:
        unbaptized_adults = unbaptized_paginator.page(1)
    except EmptyPage:
        unbaptized_adults = unbaptized_paginator.page(unbaptized_paginator.num_pages)

    # Children ready for baptism (7-12 years old, not baptized)
    seven_years_ago = today.replace(year=today.year - 7)
    twelve_years_ago = today.replace(year=today.year - 12)
    ready_for_baptism_list = Lewenilotu.objects.filter(
        Q(papitaiso='sega') | Q(papitaiso='') | Q(papitaiso__isnull=True),
        date_of_birth__lte=seven_years_ago,
        date_of_birth__gte=twelve_years_ago
    ).select_related('valenilotu').order_by('valenilotu', 'date_of_birth')

    # Pagination for ready for baptism
    ready_baptism_page = request.GET.get('ready_baptism_page', 1)
    ready_baptism_paginator = Paginator(ready_for_baptism_list, 10)
    try:
        ready_for_baptism = ready_baptism_paginator.page(ready_baptism_page)
    except PageNotAnInteger:
        ready_for_baptism = ready_baptism_paginator.page(1)
    except EmptyPage:
        ready_for_baptism = ready_baptism_paginator.page(ready_baptism_paginator.num_pages)

    # Unmarried adults (25+ years old)
    twentyfive_years_ago = today.replace(year=today.year - 25)
    unmarried_adults = Lewenilotu.objects.filter(
        Q(vakamau='sega') | Q(vakamau='') | Q(vakamau__isnull=True),
        date_of_birth__lte=twentyfive_years_ago
    ).count()

    # ══════════════════════════════════════════════════════════════
    # LEADERSHIP HEALTH
    # ══════════════════════════════════════════════════════════════

    # Churches without key leaders
    churches_no_vakatawa = Valenilotu.objects.filter(
        Q(yaca_ni_vakatawa='') | Q(yaca_ni_vakatawa__isnull=True)
    )

    churches_no_tuirara = Valenilotu.objects.filter(
        Q(tuirara='') | Q(tuirara__isnull=True)
    )

    churches_no_vunivola = Valenilotu.objects.filter(
        Q(vunivola='') | Q(vunivola__isnull=True)
    )

    churches_no_dauniyau = Valenilotu.objects.filter(
        Q(dauniyau='') | Q(dauniyau__isnull=True)
    )

    # Churches with complete leadership (all 4 key positions filled)
    churches_complete_leadership = Valenilotu.objects.exclude(
        Q(yaca_ni_vakatawa='') | Q(yaca_ni_vakatawa__isnull=True)
    ).exclude(
        Q(tuirara='') | Q(tuirara__isnull=True)
    ).exclude(
        Q(vunivola='') | Q(vunivola__isnull=True)
    ).exclude(
        Q(dauniyau='') | Q(dauniyau__isnull=True)
    ).count()

    # ══════════════════════════════════════════════════════════════
    # ENGAGEMENT METRICS
    # ══════════════════════════════════════════════════════════════

    # Members not in any Veitokani
    members_no_veitokani = Lewenilotu.objects.filter(
        mata_i_soqosoqo__isnull=True
    ).select_related('valenilotu')

    # Members not in any Matasiga or Matasiga Levu
    members_no_matasiga = Lewenilotu.objects.filter(
        matasiga__isnull=True,
        matasiga_levu__isnull=True
    ).select_related('valenilotu')

    # Members with no church role assigned
    members_no_role = Lewenilotu.objects.filter(
        Q(tavi_vakalotu='') | Q(tavi_vakalotu__isnull=True)
    ).count()

    # Members with special skills
    members_with_skills = Lewenilotu.objects.exclude(
        Q(special_skills='') | Q(special_skills__isnull=True)
    ).count()

    # Inactive members (no attendance in last 3 months)
    three_months_ago = today - timedelta(days=90)
    active_member_ids = AttendanceRecord.objects.filter(
        session__date__gte=three_months_ago
    ).values_list('member_id', flat=True).distinct()

    inactive_members_list = Lewenilotu.objects.exclude(
        id__in=active_member_ids
    ).select_related('valenilotu').order_by('valenilotu', 'yaca_ni_vavakoso')

    # Pagination for inactive members
    inactive_page = request.GET.get('inactive_page', 1)
    inactive_paginator = Paginator(inactive_members_list, 10)
    try:
        inactive_members = inactive_paginator.page(inactive_page)
    except PageNotAnInteger:
        inactive_members = inactive_paginator.page(1)
    except EmptyPage:
        inactive_members = inactive_paginator.page(inactive_paginator.num_pages)

    # ══════════════════════════════════════════════════════════════
    # MINISTRY PARTICIPATION
    # ══════════════════════════════════════════════════════════════

    # Department sizes
    wilivola_members = Lewenilotu.objects.filter(
        mata_i_soqosoqo__veitokani__icontains='Sunday School'
    ).count()
    myf_members = Lewenilotu.objects.filter(
        mata_i_soqosoqo__veitokani__icontains='MYF'
    ).exclude(
        mata_i_soqosoqo__veitokani__icontains='Junior'
    ).count()

    jmyf_members = Lewenilotu.objects.filter(
        mata_i_soqosoqo__veitokani__icontains='Junior'
    ).count()

    turaga_members = Lewenilotu.objects.filter(
    mata_i_soqosoqo__veitokani='Soqosoqo ni Turaga'
    ).count()

    marama_members = Lewenilotu.objects.filter(
        mata_i_soqosoqo__veitokani='Soqosoqo ni Marama'
    ).count()

    # ══════════════════════════════════════════════════════════════
    # PASTORAL CARE NEEDS
    # ══════════════════════════════════════════════════════════════

    # Members needing visits
    members_needing_visits_list = Lewenilotu.objects.filter(
        veisiko='veivuke'
    ).select_related('valenilotu').order_by('valenilotu', 'yaca_ni_vavakoso')

    # Pagination for pastoral care
    pastoral_page = request.GET.get('pastoral_page', 1)
    pastoral_paginator = Paginator(members_needing_visits_list, 10)
    try:
        members_needing_visits = pastoral_paginator.page(pastoral_page)
    except PageNotAnInteger:
        members_needing_visits = pastoral_paginator.page(1)
    except EmptyPage:
        members_needing_visits = pastoral_paginator.page(pastoral_paginator.num_pages)

    # Sick/elderly members
    sick_members = Lewenilotu.objects.filter(
        veisiko='tvmtsemalumu'
    ).select_related('valenilotu')

    # By church for workload distribution
    pastoral_care_by_church = Lewenilotu.objects.filter(
        Q(veisiko='veivuke') | Q(veisiko='tvmtsemalumu')
    ).values(
        'valenilotu__valenilotu'
    ).annotate(
        count=Count('id')
    ).order_by('-count')

    # ══════════════════════════════════════════════════════════════
    # AGE ANALYSIS
    # ══════════════════════════════════════════════════════════════

    # Calculate average age per church
    churches_with_avg_age = []
    for church in Valenilotu.objects.all():
        members = church.members.filter(date_of_birth__isnull=False)
        if members.exists():
            ages = [m.age for m in members if m.age]
            if ages:
                avg_age = sum(ages) / len(ages)
                churches_with_avg_age.append({
                    'church': church,
                    'avg_age': round(avg_age, 1),
                    'member_count': members.count()
                })

    churches_with_avg_age.sort(key=lambda x: x['avg_age'], reverse=True)

    # Aging congregations (avg age > 50)
    aging_congregations = [c for c in churches_with_avg_age if c['avg_age'] > 50]

    # Young congregations (avg age < 35)
    young_congregations = [c for c in churches_with_avg_age if c['avg_age'] < 35]

    # ══════════════════════════════════════════════════════════════
    # CHURCH ORGANIZATION STATISTICS
    # ══════════════════════════════════════════════════════════════

    # Total churches
    total_churches = Valenilotu.objects.count()

    # Churches with member counts
    churches_with_counts = Valenilotu.objects.annotate(
        member_count=Count('members')
    ).order_by('-member_count')[:13]

    # Total Matasiga
    total_matasiga = Matasiga.objects.count()
    matasiga_with_counts = Matasiga.objects.annotate(
        member_count=Count('members')
    ).order_by('-member_count')[:5]

    # Total Matasiga Levu
    total_matasiga_levu = MatasigaLevu.objects.count()

    # Total Veitokani
    total_veitokani = Veitokani.objects.count()
    veitokani_with_counts = Veitokani.objects.annotate(
        member_count=Count('members')
    ).order_by('-member_count')[:5]

    # Active vs Inactive Veitokani
    active_veitokani = Veitokani.objects.annotate(
        member_count=Count('members')
    ).filter(member_count__gt=0).count()

    inactive_veitokani = Veitokani.objects.annotate(
        member_count=Count('members')
    ).filter(member_count=0).count()

    # ══════════════════════════════════════════════════════════════
    # SIGA DINA ELIGIBILITY (12+ years old, still in Siga Tuberi)
    # ══════════════════════════════════════════════════════════════

    eligible_for_siga_dina_list = Lewenilotu.objects.filter(
        date_of_birth__lte=twelve_years_ago,
        tutu_vakalotu=TutuVakalotu.SIGA_TUBERI
    ).select_related('valenilotu').order_by('date_of_birth')

    # Pagination for Siga Dina eligibility
    siga_dina_page = request.GET.get('siga_dina_page', 1)
    siga_dina_paginator = Paginator(eligible_for_siga_dina_list, 10)
    try:
        eligible_for_siga_dina = siga_dina_paginator.page(siga_dina_page)
    except PageNotAnInteger:
        eligible_for_siga_dina = siga_dina_paginator.page(1)
    except EmptyPage:
        eligible_for_siga_dina = siga_dina_paginator.page(siga_dina_paginator.num_pages)

    # Count by church
    eligible_by_church = eligible_for_siga_dina_list.values(
        'valenilotu__valenilotu'
    ).annotate(
        count=Count('id')
    ).order_by('-count')

    # ══════════════════════════════════════════════════════════════
    # ATTENDANCE STATISTICS
    # ══════════════════════════════════════════════════════════════

    # Recent attendance (last 30 days)
    thirty_days_ago = today - timedelta(days=30)
    recent_attendance = AttendanceSession.objects.filter(
        date__gte=thirty_days_ago
    ).count()

    # Average attendance this month
    monthly_sessions = AttendanceSession.objects.filter(
        date__gte=current_month_start
    ).annotate(
        attendance_count=Count('attendance_records')
    )

    avg_monthly_attendance = 0
    if monthly_sessions.exists():
        total_att = sum(s.attendance_count for s in monthly_sessions)
        avg_monthly_attendance = total_att / monthly_sessions.count()

    # Church with best attendance rate (this month)
    churches_attendance = []
    for church in Valenilotu.objects.all():
        sessions = AttendanceSession.objects.filter(
            valenilotu=church,
            date__gte=current_month_start
        )
        if sessions.exists():
            total_members = church.members.count()
            if total_members > 0:
                avg_attendance = sum(s.total_attendance for s in sessions) / sessions.count()
                percentage = (avg_attendance / total_members) * 100
                churches_attendance.append({
                    'church': church,
                    'percentage': round(percentage, 1),
                    'avg_attendance': round(avg_attendance, 1),
                    'total_members': total_members
                })

    churches_attendance.sort(key=lambda x: x['percentage'], reverse=True)
    top_attendance_churches = churches_attendance[:5]
    low_attendance_churches = [c for c in churches_attendance if c['percentage'] < 50][-5:] if churches_attendance else []

    # ══════════════════════════════════════════════════════════════
    # UPCOMING EVENTS
    # ══════════════════════════════════════════════════════════════

    upcoming_events = Veikaeyaco.objects.filter(
        created_at__gte=today - timedelta(days=7)
    ).select_related('valenilotu').order_by('-created_at')[:5]

    # ══════════════════════════════════════════════════════════════
    # RECENT ACTIVITY
    # ══════════════════════════════════════════════════════════════

   # Recently added members
    recent_members = Lewenilotu.objects.order_by('-created_at')[:5]

    # Upcoming birthdays (next 30 days)
    upcoming_birthdays = []

    today = date.today()
    members_with_dob = Lewenilotu.objects.filter(date_of_birth__isnull=False)

    for member in members_with_dob:
        dob = member.date_of_birth

        # ---- Safe birthday calculation (handles Feb 29) ----
        year = today.year
        month = dob.month
        day = min(dob.day, calendar.monthrange(year, month)[1])
        next_birthday = date(year, month, day)

        # If birthday already passed this year
        if next_birthday < today:
            year += 1
            day = min(dob.day, calendar.monthrange(year, month)[1])
            next_birthday = date(year, month, day)

        days_until = (next_birthday - today).days

        if 0 <= days_until <= 30:
            upcoming_birthdays.append({
                'member': member,
                'date': next_birthday,
                'days_until': days_until,
                'age': next_birthday.year - dob.year
            })

    # Sort by closest birthday
    upcoming_birthdays.sort(key=lambda x: x['days_until'])

    # Limit to 10
    upcoming_birthdays = upcoming_birthdays[:10]

    # ══════════════════════════════════════════════════════════════
    # COMPREHENSIVE CONTEXT
    # ══════════════════════════════════════════════════════════════

     # Total members
    total_members = Lewenilotu.objects.count()

    context = {
        # Member stats
        'total_members': total_members,
        'male_count': male_count,
        'female_count': female_count,
        'siga_dina_count': siga_dina_count,
        'siga_tuberi_count': siga_tuberi_count,
        'children_count': children_count,
        'youth_count': youth_count,
        'adults_count': adults_count,
        'baptized_count': baptized_count,
        'married_count': married_count,

        # Tavi Vakalotu stats
        'tavi_vakalotu_stats': tavi_vakalotu_stats,
        'talatala_total': talatala_total,
        'vakatawa_total': vakatawa_total,
        'dauvunau_total': dauvunau_total,

        # Membership Trends
        'new_members_this_month': new_members_this_month,
        'new_members_last_month': new_members_last_month,
        'new_members_this_year': new_members_this_year,
        'growth_rate': round(growth_rate, 1),

        # Baptism & Marriage (Paginated)
        'unbaptized_adults': unbaptized_adults,
        'unbaptized_adults_count': unbaptized_adults_list.count(),
        'ready_for_baptism': ready_for_baptism,
        'ready_for_baptism_count': ready_for_baptism_list.count(),
        'unmarried_adults': unmarried_adults,

        # Leadership Health
        'churches_no_vakatawa': churches_no_vakatawa,
        'churches_no_vakatawa_count': churches_no_vakatawa.count(),
        'churches_no_tuirara': churches_no_tuirara,
        'churches_no_tuirara_count': churches_no_tuirara.count(),
        'churches_no_vunivola': churches_no_vunivola,
        'churches_no_vunivola_count': churches_no_vunivola.count(),
        'churches_no_dauniyau': churches_no_dauniyau,
        'churches_no_dauniyau_count': churches_no_dauniyau.count(),
        'churches_complete_leadership': churches_complete_leadership,

        # Engagement (Paginated)
        'members_no_veitokani': members_no_veitokani,
        'members_no_veitokani_count': members_no_veitokani.count(),
        'members_no_matasiga': members_no_matasiga,
        'members_no_matasiga_count': members_no_matasiga.count(),
        'members_no_role': members_no_role,
        'members_with_skills': members_with_skills,
        'inactive_members': inactive_members,
        'inactive_members_count': inactive_members_list.count(),

        # Ministry Participation
        'wilivola_members': wilivola_members,
        'myf_members': myf_members,
        'jmyf_members': jmyf_members,
        'turaga_members': turaga_members,
        'marama_members': marama_members,

        # Pastoral Care (Paginated)
        'members_needing_visits': members_needing_visits,
        'members_needing_visits_count': members_needing_visits_list.count(),
        'sick_members': sick_members,
        'sick_members_count': sick_members.count(),
        'pastoral_care_by_church': pastoral_care_by_church,

        # Age Analysis
        'churches_with_avg_age': churches_with_avg_age[:10],
        'aging_congregations': aging_congregations,
        'aging_congregations_count': len(aging_congregations),
        'young_congregations': young_congregations,

        # Organization stats
        'total_churches': total_churches,
        'churches_with_counts': churches_with_counts,
        'total_matasiga': total_matasiga,
        'matasiga_with_counts': matasiga_with_counts,
        'total_matasiga_levu': total_matasiga_levu,
        'total_veitokani': total_veitokani,
        'veitokani_with_counts': veitokani_with_counts,
        'active_veitokani': active_veitokani,
        'inactive_veitokani': inactive_veitokani,

        # Siga Dina eligibility (Paginated)
        'eligible_for_siga_dina': eligible_for_siga_dina,
        'eligible_count': eligible_for_siga_dina_list.count(),
        'eligible_by_church': eligible_by_church,

        # Attendance
        'recent_attendance': recent_attendance,
        'avg_monthly_attendance': round(avg_monthly_attendance, 1),
        'top_attendance_churches': top_attendance_churches,
        'low_attendance_churches': low_attendance_churches,

        # Events
        'upcoming_events': upcoming_events,

        # Recent activity
        'recent_members': recent_members,
        'upcoming_birthdays': upcoming_birthdays,
    }

    return render(request, 'datahub/main_dashboard.html', context)