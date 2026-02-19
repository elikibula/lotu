from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from datetime import date
from django.urls import path, reverse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count
from .models import AttendanceSession, AttendanceRecord, VisitorRecord, Lewenilotu
from django.http import JsonResponse

from .models import (
    Lewenilotu,
    Matasiga,
    MatasigaLevu,
    Valenilotu,
    Veitokani,
    Veikaeyaco,
    ValenilotuImage,
    TutuVakalotu,
    Tabacakacaka,
)


# ============================================
# INLINE ADMINS
# ============================================

class ValenilotuImageInline(admin.TabularInline):
    model = ValenilotuImage
    extra = 1
    fields = ('image', 'caption', 'order', 'preview')
    readonly_fields = ('preview', 'uploaded_at')

    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 100px; border-radius: 4px;"/>', 
                obj.image.url
            )
        return "-"
    preview.short_description = "Preview"


@admin.register(Valenilotu)
class ValenilotuAdmin(admin.ModelAdmin):
    list_display = (
        'valenilotu',
        'address',
        'phone_contact',
        'vakatawa_preview',
        'tuirara_preview',
        'image_count',
    )
    list_filter = ('address', 'created_at')
    search_fields = (
        'valenilotu',
        'yaca_ni_vakatawa',
        'tuirara',
        'address',
    )
    inlines = [ValenilotuImageInline]
    readonly_fields = ('slug', 'created_at', 'updated_at')
    ordering = ('valenilotu',)
    
    fieldsets = (
        (None, {
            'fields': ('valenilotu', 'slug', 'address', 'phone_contact')
        }),
        
        (_("Qase nai Vakatawa"), {
            'fields': (
                ('yaca_ni_vakatawa', 'phone_vakatawa'),
                'photo_vakatawa',
            )
        }),
        
        (_("Vukevuke ni Vakatawa"), {
            'fields': (
                ('vukevuke_ni_vakatawa', 'phone_vukevuke_vakatawa'),
                'photo_vukevuke_vakatawa',
            )
        }),
        
        (_("Tuirara ni Valenilotu"), {
            'fields': (
                ('tuirara', 'phone_tuirara'),
                'photo_tuirara',
            )
        }),
        
        (_("Vukevuke ni Tuirara"), {
            'fields': (
                ('vukevuke_ni_tuirara', 'phone_vukevuke_tuirara'),
                'photo_vukevuke_tuirara',
            )
        }),
        
        (_("Administration"), {
            'fields': (
                ('vunivola', 'phone_vunivola'),
                'photo_vunivola',
                ('dauniyau', 'phone_dauniyau'),
                'photo_dauniyau',
            )
        }),
        
        (_("Liuliu ni Veisoqosoqo"), {
            'fields': (
                ('liuliu_turaga', 'phone_liuliu_turaga'),
                'photo_liuliu_turaga',
                ('liuliu_marama', 'phone_liuliu_marama'),
                'photo_liuliu_marama',
                ('liuliu_myf', 'phone_liuliu_myf'),
                'photo_liuliu_myf',
                ('liuliu_jmyf', 'phone_liuliu_jmyf'),
                'photo_liuliu_jmyf',
                ('liuliu_wilivola', 'phone_liuliu_wilivola'),
                'photo_liuliu_wilivola',
            )
        }),
        
        (_("Additional Information"), {
            'fields': ('vakamacala_tale_eso',)
        }),
        
        (_("Timestamps"), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

    def vakatawa_preview(self, obj):
        if obj.photo_vakatawa:
            return format_html(
                '<img src="{}" style="max-height: 60px; border-radius: 50%;"/>', 
                obj.photo_vakatawa.url
            )
        return "-"
    vakatawa_preview.short_description = "Vakatawa"

    def tuirara_preview(self, obj):
        if obj.photo_tuirara:
            return format_html(
                '<img src="{}" style="max-height: 60px; border-radius: 50%;"/>', 
                obj.photo_tuirara.url
            )
        return "-"
    tuirara_preview.short_description = "Tuirara"
    
    def image_count(self, obj):
        count = obj.images.count()
        if count > 0:
            return format_html(
                '<span style="color: green; font-weight: bold;">{} image{}</span>',
                count,
                's' if count != 1 else ''
            )
        return "-"
    image_count.short_description = "Gallery"


@admin.register(ValenilotuImage)
class ValenilotuImageAdmin(admin.ModelAdmin):
    list_display = ('valenilotu', 'preview', 'caption', 'order', 'uploaded_at')
    list_filter = ('valenilotu', 'uploaded_at')
    search_fields = ('caption', 'valenilotu__valenilotu')
    list_editable = ('order',)
    ordering = ('valenilotu', 'order')

    def preview(self, obj):
        if obj.image:
            return format_html(
                '<img src="{}" style="max-height: 80px; border-radius: 4px;"/>', 
                obj.image.url
            )
        return "-"
    preview.short_description = "Preview"

# ============================================
# MATASIGA ADMIN
# ============================================

@admin.register(Matasiga)
class MatasigaAdmin(admin.ModelAdmin):
    list_display = (
        'matasiga',
        'valenilotu',
        'liuliu_ni_matasiga',
        'phone_contact',
        'member_count',
    )
    list_filter = ('valenilotu',)
    search_fields = (
        'matasiga',
        'liuliu_ni_matasiga',
        'phone_contact',
        'vanua_dau_soqoni_kina',
    )
    ordering = ('matasiga',)
    
    def member_count(self, obj):
        count = obj.members.count()
        return format_html(
            '<span style="font-weight: bold;">{}</span>',
            count
        )
    member_count.short_description = "Members"


# ============================================
# MATASIGA LEVU ADMIN
# ============================================

@admin.register(MatasigaLevu)
class MatasigaLevuAdmin(admin.ModelAdmin):
    list_display = (
        'matasiga_levu',
        'valenilotu',
        'liuliu_ni_matasiga',
        'phone_contact',
        'member_count',
    )
    list_filter = ('valenilotu',)
    search_fields = (
        'matasiga_levu',
        'liuliu_ni_matasiga',
        'phone_contact',
        'vanua_dau_soqoni_kina',
    )
    ordering = ('matasiga_levu',)
    
    def member_count(self, obj):
        count = obj.members.count()
        return format_html(
            '<span style="font-weight: bold;">{}</span>',
            count
        )
    member_count.short_description = "Members"


# ============================================
# VEITOKANI ADMIN
# ============================================

@admin.register(Veitokani)
class VeitokaniAdmin(admin.ModelAdmin):
    list_display = (
        'veitokani',
        'valenilotu',
        'liuliu_ni_veitokani',
        'vunivola_ni_veitokani',
        'member_count',
    )
    list_filter = ('valenilotu',)
    search_fields = (
        'veitokani',
        'liuliu_ni_veitokani',
        'vunivola_ni_veitokani',
        'dauniyau_ni_veitokani',
    )
    ordering = ('veitokani',)
    
    def member_count(self, obj):
        count = obj.members.count()
        return format_html(
            '<span style="font-weight: bold;">{}</span>',
            count
        )
    member_count.short_description = "Members"


# ============================================
# LEWENILOTU ADMIN (Enhanced with Siga Dina Alerts)
# ============================================

@admin.register(Lewenilotu)
class LewenilotuAdmin(admin.ModelAdmin):
    list_display = (
        'yaca_ni_vavakoso',
        'yaca_ni_vuvale',
        'get_age',
        'tagane_se_yalewa',
        'valenilotu',
        'tutu_vakalotu',
        'tavi_vakalotu',
        'siga_dina_eligibility_status',
        'veisiko',
    )
    list_filter = (
        'tagane_se_yalewa',
        'tutu_vakalotu',
        'tavi_vakalotu',
        'veisiko',
        'papitaiso',
        'vakamau',
        'valenilotu',
        'matasiga',
        'matasiga_levu',
        'mata_i_soqosoqo',
    )
    search_fields = (
        'yaca_ni_vavakoso',
        'yaca_ni_vuvale',
        'phone_contact',
        'email',
        'nona_tikotiko',
    )
    date_hierarchy = 'date_of_birth'
    readonly_fields = ('created_at', 'updated_at', 'get_age')
    ordering = ('yaca_ni_vavakoso',)
    actions = ['promote_to_siga_dina_action', 'mark_alerts_acknowledged']
    
    fieldsets = (
        (_("Personal Information"), {
            'fields': (
                'yaca_ni_vuvale',
                'yaca_ni_vavakoso',
                'date_of_birth',
                'get_age',
                'tagane_se_yalewa',
                'phone_contact',
                'email',  
                'nona_tikotiko',
            )
        }),
        (_("Nona Valenilotu"), {
            'fields': (
                'valenilotu',
                'matasiga',
                'matasiga_levu',
                'mata_i_soqosoqo',
            )
        }),
        (_("Papitaiso kei na Vakamau"), {
            'fields': (
                'papitaiso',
                'date_papitaiso_kina',
                'vakamau',
                'date_vakamau_kina',
            )
        }),
        (_("Tutu kei nai Tavi vakalotu"), {
            'fields': (
                'tutu_vakalotu',
                'date_sigadina_kina',
                'tavi_vakalotu',
                'yabaki_tekivu_kina',
                'yabaki_lutu_kina',
                'vakamacala_ni_tavivakalotu',
            )
        }),
        (_("Cakacaka kei na nona Skillset"), {
            'fields': (
                'cakacaka_vakalotu',
                'yabaki_tekivu_cakacaka',
                'vakamacala_ni_cakacaka',
                'special_skills',
            )
        }),
        (_("Gadrevi ni Veisiko keina Veika tale eso"), {
            'fields': (
                'veisiko',
                'vakamacala_tale_eso',
            )
        }),
        (_("Timestamps"), {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at'),
        }),
    )

    def get_age(self, obj):
        """Display current age"""
        if obj.age is not None:
            return f"{obj.age} years"
        return '—'
    get_age.short_description = 'Age'
    get_age.admin_order_field = 'date_of_birth'

    def siga_dina_eligibility_status(self, obj):
        """Show visual alert for eligible members"""
        if obj.needs_siga_dina_alert:
            return format_html(
                '<span style="color: red; font-weight: bold;">⚠️ READY FOR SIGA DINA</span>'
            )
        elif obj.is_eligible_for_siga_dina:
            return format_html(
                '<span style="color: orange;">Already eligible</span>'
            )
        elif obj.tutu_vakalotu == TutuVakalotu.SIGA_DINA:
            return format_html(
                '<span style="color: green;">✓ Already Siga Dina</span>'
            )
        return '—'
    siga_dina_eligibility_status.short_description = 'Siga Dina Status'

    def promote_to_siga_dina_action(self, request, queryset):
        """Bulk action to promote members to Siga Dina"""
        from django.contrib import messages
        promoted = 0
        for member in queryset:
            if member.promote_to_siga_dina():
                promoted += 1
        
        self.message_user(
            request,
            f'{promoted} member(s) promoted to Siga Dina.',
            messages.SUCCESS
        )
    promote_to_siga_dina_action.short_description = 'Promote selected to Siga Dina'

    def mark_alerts_acknowledged(self, request, queryset):
        """Mark alerts as acknowledged without changing status"""
        from django.contrib import messages
        queryset.update(siga_dina_alert_sent=True)
        self.message_user(
            request,
            f'Alerts acknowledged for {queryset.count()} member(s).',
            messages.SUCCESS
        )
    mark_alerts_acknowledged.short_description = 'Mark alerts as acknowledged'

    def changelist_view(self, request, extra_context=None):
        """Add alert count to admin changelist"""
        extra_context = extra_context or {}
        
        # Count members eligible for Siga Dina
        eligible_count = Lewenilotu.objects.filter(
            date_of_birth__lte=date.today().replace(year=date.today().year - 12),
            tutu_vakalotu=TutuVakalotu.SIGA_TUBERI,
            siga_dina_alert_sent=False
        ).count()
        
        extra_context['eligible_count'] = eligible_count
        
        # Add alert message
        if eligible_count > 0:
            from django.contrib import messages
            messages.warning(
                request,
                f'{eligible_count} member(s) are eligible for Siga Dina training!'
            )
        
        return super().changelist_view(request, extra_context)


# ============================================
# VEIKAEYACO ADMIN
# ============================================

@admin.register(Veikaeyaco)
class VeikaeyacoAdmin(admin.ModelAdmin):
    list_display = (
        'get_veika_e_yaco_display',
        'valenilotu',
        'veika_tale_eso',
        'created_at',
    )
    list_filter = (
        'veika_e_yaco',
        'valenilotu',
        'created_at',
    )
    search_fields = (
        'veika_tale_eso',
        'veika_e_vakayacori',
        'vakamacala_tale_eso',
    )
    date_hierarchy = 'created_at'
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    
    fieldsets = (
        (None, {
            'fields': (
                'veika_e_yaco',
                'veika_tale_eso',
                'valenilotu',
            )
        }),
        (_("Details"), {
            'fields': (
                'veika_e_vakayacori',
                'vakamacala_tale_eso',
            )
        }),
        (_("Timestamps"), {
            'classes': ('collapse',),
            'fields': ('created_at', 'updated_at'),
        }),
    )


# ============================================
#  ATTENDANCE
# ============================================


class AttendanceRecordInline(admin.TabularInline):
    model = AttendanceRecord
    extra = 0
    fields = ('member', 'check_in_time', 'notes')
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Filter members based on selected valenilotu"""
        if db_field.name == "member":
            # Get the session being edited
            if request.resolver_match.kwargs.get('object_id'):
                try:
                    session = AttendanceSession.objects.get(
                        pk=request.resolver_match.kwargs['object_id']
                    )
                    if session.valenilotu:
                        kwargs["queryset"] = Lewenilotu.objects.filter(
                            valenilotu=session.valenilotu
                        ).order_by('yaca_ni_vavakoso')
                except AttendanceSession.DoesNotExist:
                    pass
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


class VisitorRecordInline(admin.TabularInline):
    model = VisitorRecord
    extra = 1
    fields = ('name', 'phone', 'address', 'follow_up_needed', 'notes')


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = (
        'date',
        'valenilotu',
        'service_type',
        'time_start',
        'attendance_count',
        'male_female_split',
        'visitors_count_display',
        'quick_take_attendance',
    )
    list_filter = (
        'valenilotu',
        'service_type',
        'date',
    )
    search_fields = (
        'valenilotu__valenilotu',
        'notes',
    )
    date_hierarchy = 'date'
    inlines = [AttendanceRecordInline, VisitorRecordInline]
    readonly_fields = ('recorded_by', 'created_at', 'updated_at')
    
    fieldsets = (
        (_("Session Details"), {
            'fields': (
                'valenilotu',
                'service_type',
                'date',
                ('time_start', 'time_end'),
                'notes',
            )
        }),
        (_("Metadata"), {
            'fields': ('recorded_by', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    class Media:
        js = ('admin/js/attendance_filter.js',)
    
    def save_model(self, request, obj, form, change):
        """Automatically set recorded_by to current user"""
        if not obj.pk:  # Only on creation
            obj.recorded_by = request.user
        super().save_model(request, obj, form, change)
    
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:session_id>/quick-attendance/',
                self.admin_site.admin_view(self.quick_attendance_view),
                name='quick_attendance',
            ),
            path(
                'get-members/<int:valenilotu_id>/',
                self.admin_site.admin_view(self.get_members_json),
                name='get_members',
            ),
        ]
        return custom_urls + urls
    
    def get_members_json(self, request, valenilotu_id):
        """AJAX endpoint to get members for a specific church"""
        members = Lewenilotu.objects.filter(
            valenilotu_id=valenilotu_id
        ).order_by('yaca_ni_vavakoso').values(
            'id',
            'yaca_ni_vavakoso',
            'yaca_ni_vuvale',
            'tutu_vakalotu'
        )
        return JsonResponse(list(members), safe=False)
    
    def attendance_count(self, obj):
        count = obj.total_attendance
        if count > 0:
            return format_html(
                '<span style="font-weight: bold; color: green;">{}</span>',
                count
            )
        return format_html('<span style="color: gray;">0</span>')
    attendance_count.short_description = _("Total Present")
    
    def male_female_split(self, obj):
        male = obj.male_count
        female = obj.female_count
        return format_html(
            '<span style="color: blue;">♂ {}</span> / <span style="color: pink;">♀ {}</span>',
            male, female
        )
    male_female_split.short_description = _("M/F Split")
    
    def visitors_count_display(self, obj):
        count = obj.visitors_count
        if count > 0:
            return format_html(
                '<span style="font-weight: bold; color: orange;">{} visitor{}</span>',
                count,
                's' if count != 1 else ''
            )
        return '-'
    visitors_count_display.short_description = _("Visitors")
    
    def quick_take_attendance(self, obj):
        url = reverse('admin:quick_attendance', args=[obj.pk])
        return format_html(
            '<a class="button" href="{}">Quick Take Attendance</a>',
            url
        )
    quick_take_attendance.short_description = _("Actions")
    
    def quick_attendance_view(self, request, session_id):
        """Quick attendance taking interface"""
        session = get_object_or_404(AttendanceSession, pk=session_id)
        
        if request.method == 'POST':
            # Get selected member IDs
            member_ids = request.POST.getlist('members')
            
            # Clear existing attendance for this session
            session.attendance_records.all().delete()
            
            # Create new attendance records
            for member_id in member_ids:
                AttendanceRecord.objects.create(
                    session=session,
                    member_id=member_id
                )
            
            messages.success(
                request,
                f'Attendance recorded: {len(member_ids)} members present'
            )
            return redirect('admin:datahub_attendancesession_changelist')
        
        # Get all members from this church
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
            'opts': self.model._meta,
            'has_permission': True,
        }
        
        return render(
            request,
            'admin/quick_attendance.html',
            context
        )


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = (
        'member_name',
        'session_info',
        'check_in_time',
    )
    list_filter = (
        'session__valenilotu',
        'session__date',
        'session__service_type',
    )
    search_fields = (
        'member__yaca_ni_vavakoso',
        'member__yaca_ni_vuvale',
    )
    
    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        """Filter members in dropdown"""
        if db_field.name == "member":
            # Get session from URL if editing through session
            session_id = request.GET.get('session')
            if session_id:
                try:
                    session = AttendanceSession.objects.get(pk=session_id)
                    kwargs["queryset"] = Lewenilotu.objects.filter(
                        valenilotu=session.valenilotu
                    ).order_by('yaca_ni_vavakoso')
                except AttendanceSession.DoesNotExist:
                    pass
        return super().formfield_for_foreignkey(db_field, request, **kwargs)
    
    def member_name(self, obj):
        return f"{obj.member.yaca_ni_vavakoso} {obj.member.yaca_ni_vuvale}"
    member_name.short_description = _("Member")
    
    def session_info(self, obj):
        return f"{obj.session.get_service_type_display()} - {obj.session.date}"
    session_info.short_description = _("Session")


@admin.register(VisitorRecord)
class VisitorRecordAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'session_info',
        'phone',
        'follow_up_status',
    )
    list_filter = (
        'follow_up_needed',
        'session__valenilotu',
        'session__date',
    )
    search_fields = (
        'name',
        'phone',
        'address',
    )
    
    def session_info(self, obj):
        return f"{obj.session.valenilotu} - {obj.session.date}"
    session_info.short_description = _("Session")
    
    def follow_up_status(self, obj):
        if obj.follow_up_needed:
            return format_html(
                '<span style="color: orange; font-weight: bold;">⚠ Follow-up Needed</span>'
            )
        return format_html('<span style="color: green;">✓ Completed</span>')
    follow_up_status.short_description = _("Status")


@admin.register(Tabacakacaka)
class TabacakacakaAdmin(admin.ModelAdmin):

    # ══════════════════════════════════════════════════════════════
    # LIST VIEW
    # ══════════════════════════════════════════════════════════════
    list_display = (
        'tabacakacaka',
        'yaca_ni_talatala',
        'phone_talatala',
        'tuirara_levu',
        'phone_tuirara_levu',
        'vunivola',
        'dauniyau',
        'updated_at',
    )

    list_display_links = ('tabacakacaka',)

    search_fields = (
        'tabacakacaka',
        'yaca_ni_talatala',
        'tuirara_levu',
        'vukevuke_ni_tuirara_levu',
        'vunivola',
        'dauniyau',
    )

    readonly_fields = (
        'slug',
        'created_at',
        'updated_at',
        'photo_talatala_preview',
        'photo_tuirara_levu_preview',
        'photo_vukevuke_tuirara_levu_preview',
        'photo_vunivola_preview',
        'photo_dauniyau_preview',
    )

    # ══════════════════════════════════════════════════════════════
    # FORM LAYOUT (fieldsets)
    # ══════════════════════════════════════════════════════════════
    fieldsets = (
        (_("Tabacakacaka"), {
            'fields': ('tabacakacaka', 'slug'),
        }),
        (_("Talatala (Minister)"), {
            'fields': (
                'yaca_ni_talatala',
                'photo_talatala',
                'photo_talatala_preview',
                'phone_talatala',
            ),
        }),
        (_("Tuirara Levu (Church Leader)"), {
            'fields': (
                'tuirara_levu',
                'photo_tuirara_levu',
                'photo_tuirara_levu_preview',
                'phone_tuirara_levu',
            ),
        }),
        (_("Vukevuke ni Tuirara Levu (Asst. Church Leader)"), {
            'fields': (
                'vukevuke_ni_tuirara_levu',
                'photo_vukevuke_tuirara_levu',
                'photo_vukevuke_tuirara_levu_preview',
                'phone_vukevuke_tuirara_levu',
            ),
        }),
        (_("Vunivola (Secretary)"), {
            'fields': (
                'vunivola',
                'photo_vunivola',
                'photo_vunivola_preview',
                'phone_vunivola',
            ),
        }),
        (_("Dauniyau (Treasurer)"), {
            'fields': (
                'dauniyau',
                'photo_dauniyau',
                'photo_dauniyau_preview',
                'phone_dauniyau',
            ),
        }),
        (_("Vakamacala tale eso / Additional Notes"), {
            'fields': ('vakamacala_tale_eso',),
            'classes': ('collapse',),
        }),
        (_("Timestamps"), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',),
        }),
    )

    # ══════════════════════════════════════════════════════════════
    # PHOTO PREVIEW HELPERS
    # ══════════════════════════════════════════════════════════════
    @admin.display(description=_("Preview"))
    def photo_talatala_preview(self, obj):
        if obj.photo_talatala:
            return format_html(
                '<img src="{}" style="height:80px; border-radius:6px;" />',
                obj.photo_talatala.url
            )
        return _("No photo uploaded")

    @admin.display(description=_("Preview"))
    def photo_tuirara_levu_preview(self, obj):
        if obj.photo_tuirara_levu:
            return format_html(
                '<img src="{}" style="height:80px; border-radius:6px;" />',
                obj.photo_tuirara_levu.url
            )
        return _("No photo uploaded")

    @admin.display(description=_("Preview"))
    def photo_vukevuke_tuirara_levu_preview(self, obj):
        if obj.photo_vukevuke_tuirara_levu:
            return format_html(
                '<img src="{}" style="height:80px; border-radius:6px;" />',
                obj.photo_vukevuke_tuirara_levu.url
            )
        return _("No photo uploaded")

    @admin.display(description=_("Preview"))
    def photo_vunivola_preview(self, obj):
        if obj.photo_vunivola:
            return format_html(
                '<img src="{}" style="height:80px; border-radius:6px;" />',
                obj.photo_vunivola.url
            )
        return _("No photo uploaded")

    @admin.display(description=_("Preview"))
    def photo_dauniyau_preview(self, obj):
        if obj.photo_dauniyau:
            return format_html(
                '<img src="{}" style="height:80px; border-radius:6px;" />',
                obj.photo_dauniyau.url
            )
        return _("No photo uploaded")


# ============================================
# CUSTOM ADMIN SITE CONFIGURATION
# ============================================

admin.site.site_header = "TC Kalabu Administration"
admin.site.site_title = "TC Kalabu Admin Portal"
admin.site.index_title = "Welcome to TC Kalabu Administration"


