from django.db import models
from django.utils.translation import gettext_lazy as _
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from django.contrib.auth.models import User



class Gender(models.TextChoices):
    TAGANE = "Tgn", _("Tagane")
    YALEWA = "Ylw", _("Yalewa")


class TutuVakalotu(models.TextChoices):
    SIGA_DINA     = "sigadina",    _("Siga Dina")
    SIGA_TUBERI   = "sigatuberi",  _("Siga Tuberi")


class TaviVakalotu(models.TextChoices):
    TALATALA_VAKACEGU    = "talcg",   _("Talatala Vakacegu")
    TALATA_YACO          = "talyc",   _("Talata Yaco")
    TALATALA_VAKATOVOLEI = "taltv",   _("Talatala Vakatovolei")
    VAKATAWA_VAKACEGU    = "vktwcg",  _("Vakatawa Vakacegu")
    VAKATAWA_YACO        = "vktwyc",  _("Vakatawa Yaco")
    VAKATAWA_CAVUTI      = "vktwcv",  _("Vakatawa Cavuti")
    VAKATAWA_VAKATOVOLEI = "vktwtv",  _("Vakatawa Vakatovolei")
    DAUVUNAU_VAKACEGU    = "dvncg",   _("Dauvunau Vakacegu")
    DAUVUNAU_YACO        = "dvnyc",   _("Dauvunau Yaco")
    DAUVUNAU_VAKATOVOLEI = "dvntv",   _("Dauvunau Vakatovolei")
    DAUCAKA_MASUMASU     = "dcms",    _("Daucaka Masumasu")
    LEWENI_VAVAKOSO      = "lwnvk",   _("Leweni Vavakoso")


class Toki(models.TextChoices):
    TOKI_MAI  = "tm", _("Toki Mai")
    TOKI_YANI = "ty", _("Toki Yani")


class Papitaiso(models.TextChoices):
    IO            = "io",   _("Io")
    SEGA          = "sega", _("Sega")
    SEGA_NI_KILAI = "str",  _("Sega ni kilai")


class Vakamau(models.TextChoices):
    IO            = "io",   _("Io")
    SEGA          = "sega", _("Sega")
    SEGA_NI_KILAI = "str",  _("Sega ni kilai")


class KaEYaco(models.TextChoices):
    TOKI_MAI       = "tm",  _("Toki Mai")
    TOKI_YANI      = "ty",  _("Toki Yani")
    VAKAMAU        = "vkm", _("Vakamau")
    MATE           = "mt",  _("Mate")
    VEIKA_TALE_ESO = "vkt", _("Veika Tale Eso")


class Veisiko(models.TextChoices):
    VEIVUKE                  = "veivuke",           _("Veivuke")
    TAUVIMATE_SE_MALUMALUMU = "tvmtsemalumu",      _("Tauvimate se Malumalumu")
    VEIKA_TALE_ESO           = "vtaleso",          _("Veika Tale Eso")


from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils.text import slugify


class Tabacakacaka(models.Model):
    # ══════════════════════════════════════════════════════════════
    # MAIN IDENTIFIER
    # ══════════════════════════════════════════════════════════════
    tabacakacaka = models.CharField(max_length=255, verbose_name=_("Tabacakacaka"))  
    slug = models.SlugField(max_length=255, unique=True, blank=True)                 

    # ══════════════════════════════════════════════════════════════
    # Talatala (Minister)
    # ══════════════════════════════════════════════════════════════
    yaca_ni_talatala = models.CharField(max_length=255, blank=True, verbose_name=_("Yaca ni Talatala"))
    photo_talatala = models.ImageField(upload_to='valenilotu/talatala/', blank=True, null=True, verbose_name=_("Photo of Talatala"))
    phone_talatala = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Talatala"))

    # ══════════════════════════════════════════════════════════════
    # TUIRARA LEVU (Church Leader)
    # ══════════════════════════════════════════════════════════════
    tuirara_levu = models.CharField(max_length=255, blank=True, verbose_name=_("Tuirara Levu"))
    photo_tuirara_levu = models.ImageField(upload_to='valenilotu/tuirara_levu/', blank=True, null=True, verbose_name=_("Photo of Tuirara Levu"))
    phone_tuirara_levu = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Tuirara Levu"))

    # ══════════════════════════════════════════════════════════════
    # VUKEVUKE NI TUIRARA (Assistant Church Leader)
    # ══════════════════════════════════════════════════════════════
    vukevuke_ni_tuirara_levu = models.CharField(max_length=255, blank=True, verbose_name=_("Vukevuke ni Tuirara Levu"))
    photo_vukevuke_tuirara_levu = models.ImageField(upload_to='valenilotu/vukevuke_tuirara_levu/', blank=True, null=True, verbose_name=_("Photo of Vukevuke ni Tuirara Levu"))
    phone_vukevuke_tuirara_levu = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Vukevuke ni Tuirara Levu"))

    # ══════════════════════════════════════════════════════════════
    # VUNIVOLA (Secretary)
    # ══════════════════════════════════════════════════════════════
    vunivola = models.CharField(max_length=255, blank=True, verbose_name=_("Vunivola"))
    photo_vunivola = models.ImageField(upload_to='valenilotu/vunivola/', blank=True, null=True, verbose_name=_("Photo of Vunivola"))
    phone_vunivola = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Vunivola"))

    # ══════════════════════════════════════════════════════════════
    # DAUNIYAU (Treasurer)
    # ══════════════════════════════════════════════════════════════
    dauniyau = models.CharField(max_length=255, blank=True, verbose_name=_("Dauniyau"))
    photo_dauniyau = models.ImageField(upload_to='valenilotu/dauniyau/', blank=True, null=True, verbose_name=_("Photo of Dauniyau"))
    phone_dauniyau = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Dauniyau"))

    # ══════════════════════════════════════════════════════════════
    # OTHER INFORMATION
    # ══════════════════════════════════════════════════════════════
    vakamacala_tale_eso = models.TextField(blank=True, verbose_name=_("Vakamacala tale eso / Additional Notes"))

    # ══════════════════════════════════════════════════════════════
    # TIMESTAMPS
    # ══════════════════════════════════════════════════════════════
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug and self.tabacakacaka:
            self.slug = slugify(self.tabacakacaka)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.tabacakacaka or _("Tabacakacaka (new)")

    class Meta:
        db_table = "tabacakacaka"          
        verbose_name = "Tabacakacaka"
        verbose_name_plural = "7. Tabacakacaka"
        ordering = ["tabacakacaka"]



class Valenilotu(models.Model):
    valenilotu = models.CharField(max_length=255, blank=True, verbose_name=_("Valenilotu"))
    slug = models.SlugField(max_length=255, unique=True, blank=True, editable=False, help_text="Auto-generated from church name – used in URLs")

    # ══════════════════════════════════════════════════════════════
    # VAKATAWA (Minister)
    # ══════════════════════════════════════════════════════════════
    yaca_ni_vakatawa = models.CharField(max_length=255, blank=True, verbose_name=_("Yaca ni Vakatawa"))
    photo_vakatawa = models.ImageField(upload_to='valenilotu/vakatawa/', blank=True, null=True, verbose_name=_("Photo of Vakatawa"))
    phone_vakatawa = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Vakatawa"))

    # ══════════════════════════════════════════════════════════════
    # VUKEVUKE NI VAKATAWA (Assistant Minister)
    # ══════════════════════════════════════════════════════════════
    vukevuke_ni_vakatawa = models.CharField(max_length=255, blank=True, verbose_name=_("Vukevuke ni Vakatawa"))
    photo_vukevuke_vakatawa = models.ImageField(upload_to='valenilotu/vukevuke_vakatawa/', blank=True, null=True, verbose_name=_("Photo of Vukevuke ni Vakatawa"))
    phone_vukevuke_vakatawa = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Vukevuke ni Vakatawa"))

    # ══════════════════════════════════════════════════════════════
    # TUIRARA (Church Leader)
    # ══════════════════════════════════════════════════════════════
    tuirara = models.CharField(max_length=255, blank=True, verbose_name=_("Tuirara"))
    photo_tuirara = models.ImageField(upload_to='valenilotu/tuirara/', blank=True, null=True, verbose_name=_("Photo of Tuirara"))
    phone_tuirara = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Tuirara"))

    # ══════════════════════════════════════════════════════════════
    # VUKEVUKE NI TUIRARA (Assistant Church Leader)
    # ══════════════════════════════════════════════════════════════
    vukevuke_ni_tuirara = models.CharField(max_length=255, blank=True, verbose_name=_("Vukevuke ni Tuirara"))
    photo_vukevuke_tuirara = models.ImageField(upload_to='valenilotu/vukevuke_tuirara/', blank=True, null=True, verbose_name=_("Photo of Vukevuke ni Tuirara"))
    phone_vukevuke_tuirara = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Vukevuke ni Tuirara"))

    # ══════════════════════════════════════════════════════════════
    # VUNIVOLA (Secretary)
    # ══════════════════════════════════════════════════════════════
    vunivola = models.CharField(max_length=255, blank=True, verbose_name=_("Vunivola"))
    photo_vunivola = models.ImageField(upload_to='valenilotu/vunivola/', blank=True, null=True, verbose_name=_("Photo of Vunivola"))
    phone_vunivola = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Vunivola"))

    # ══════════════════════════════════════════════════════════════
    # DAUNIYAU (Treasurer)
    # ══════════════════════════════════════════════════════════════
    dauniyau = models.CharField(max_length=255, blank=True, verbose_name=_("Dauniyau"))
    photo_dauniyau = models.ImageField(upload_to='valenilotu/dauniyau/', blank=True, null=True, verbose_name=_("Photo of Dauniyau"))
    phone_dauniyau = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Dauniyau"))

    # ══════════════════════════════════════════════════════════════
    # LIULIU NI TURAGA (Men's Leader)
    # ══════════════════════════════════════════════════════════════
    liuliu_turaga = models.CharField(max_length=255, blank=True, verbose_name=_("Liuliu ni Turaga"))
    photo_liuliu_turaga = models.ImageField(upload_to='valenilotu/liuliu_turaga/', blank=True, null=True, verbose_name=_("Photo of Liuliu ni Turaga"))
    phone_liuliu_turaga = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Liuliu ni Turaga"))

    # ══════════════════════════════════════════════════════════════
    # LIULIU NI MARAMA (Women's Leader)
    # ══════════════════════════════════════════════════════════════
    liuliu_marama = models.CharField(max_length=255, blank=True, verbose_name=_("Liuliu ni Marama"))
    photo_liuliu_marama = models.ImageField(upload_to='valenilotu/liuliu_marama/', blank=True, null=True, verbose_name=_("Photo of Liuliu ni Marama"))
    phone_liuliu_marama = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Liuliu ni Marama"))

    # ══════════════════════════════════════════════════════════════
    # LIULIU NI MATAVEITOKANI (Youth Leader - MYF)
    # ══════════════════════════════════════════════════════════════
    liuliu_myf = models.CharField(max_length=255, blank=True, verbose_name=_("Liuliu ni Mataveitokani (MYF)"))
    photo_liuliu_myf = models.ImageField(upload_to='valenilotu/liuliu_myf/', blank=True, null=True, verbose_name=_("Photo of Liuliu ni MYF"))
    phone_liuliu_myf = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Liuliu ni MYF"))

    # ══════════════════════════════════════════════════════════════
    # LIULIU NI JUNIOR MYF (Junior Youth Leader)
    # ══════════════════════════════════════════════════════════════
    liuliu_jmyf = models.CharField(max_length=255, blank=True, verbose_name=_("Liuliu ni Junior MYF"))
    photo_liuliu_jmyf = models.ImageField(upload_to='valenilotu/liuliu_jmyf/', blank=True, null=True, verbose_name=_("Photo of Liuliu ni Junior MYF"))
    phone_liuliu_jmyf = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Liuliu ni Junior MYF"))

    # ══════════════════════════════════════════════════════════════
    # LIULIU NI WILIVOLA (Sunday School Leader)
    # ══════════════════════════════════════════════════════════════
    liuliu_wilivola = models.CharField(max_length=255, blank=True, verbose_name=_("Liuliu ni Sunday School"))
    photo_liuliu_wilivola = models.ImageField(upload_to='valenilotu/liuliu_wilivola/', blank=True, null=True, verbose_name=_("Photo of Liuliu ni Sunday School"))
    phone_liuliu_wilivola = models.CharField(max_length=255, blank=True, verbose_name=_("Phone Contact - Liuliu ni Wilivola"))

    # ══════════════════════════════════════════════════════════════
    # CHURCH CONTACT & LOCATION
    # ══════════════════════════════════════════════════════════════
    address = models.CharField(max_length=255, blank=True, verbose_name=_("Address"))
    phone_contact = models.CharField(max_length=255, blank=True, verbose_name=_("Main Church Contact"))

    # ══════════════════════════════════════════════════════════════
    # OTHER INFORMATION
    # ══════════════════════════════════════════════════════════════
    vakamacala_tale_eso = models.TextField(blank=True, verbose_name=_("Vakamacala tale eso / Additional Notes"))

    # ══════════════════════════════════════════════════════════════
    # TIMESTAMPS
    # ══════════════════════════════════════════════════════════════
    created_at = models.DateTimeField(auto_now_add=True, null=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug and self.valenilotu:
            self.slug = slugify(self.valenilotu)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.valenilotu or _("Valenilotu (new)")

    class Meta:
        db_table = "valenilotu"
        verbose_name = "Valenilotu"
        verbose_name_plural = "5. Valenilotu"
        ordering = ["valenilotu"]


class ValenilotuImage(models.Model):
    """Gallery images for each church"""
    valenilotu = models.ForeignKey(
        Valenilotu,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name=_("Valenilotu")
    )
    image = models.ImageField(
        upload_to='valenilotu/gallery/',
        verbose_name=_("Image")
    )
    caption = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Caption")
    )
    order = models.PositiveIntegerField(
        default=0,
        help_text=_("Display order (lower numbers first)")
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['order', '-uploaded_at']
        verbose_name = _("Church Gallery Image")
        verbose_name_plural = _("Church Gallery Images")

    def __str__(self):
        return f"{self.valenilotu.valenilotu} - Image {self.order}"

class ValenilotuImage(models.Model):
    """
    Multiple images for each church (gallery – building, interior, events, etc.)
    """
    valenilotu = models.ForeignKey(
        Valenilotu,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name=_("Valenilotu")
    )
    image = models.ImageField(
        upload_to='valenilotu/gallery/%Y/%m/%d/',
        verbose_name=_("Church photo")
    )
    caption = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Caption / Description")
    )
    order = models.PositiveSmallIntegerField(
        default=0,
        verbose_name=_("Display order")
    )
    uploaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "valenilotu_image"
        verbose_name = _("Church Image")
        verbose_name_plural = _("Church Images")
        ordering = ['order', 'uploaded_at']

    def __str__(self):
        return f"{self.valenilotu} – {self.caption or 'Image'}"

class Matasiga(models.Model):
    matasiga = models.CharField(max_length=255)
    valenilotu = models.ForeignKey(Valenilotu, on_delete=models.CASCADE, blank=True, null=True)
    liuliu_ni_matasiga = models.CharField(max_length=255, blank=True)
    phone_contact = models.CharField(max_length=255, blank=True)
    vanua_dau_soqoni_kina = models.TextField(blank=True)
    veika_dau_qaravi = models.TextField(blank=True)
    vakamacala_tale_eso = models.TextField(blank=True)

    def __str__(self):
        return f"{self.matasiga} ({self.valenilotu or '—'})"

    class Meta:
        db_table = "matasiga"
        verbose_name_plural = "3. Matasiga"
        ordering = ["matasiga"]


class MatasigaLevu(models.Model):
    matasiga_levu = models.CharField(max_length=255)
    valenilotu = models.ForeignKey(Valenilotu, on_delete=models.CASCADE, blank=True, null=True)
    liuliu_ni_matasiga = models.CharField(max_length=255, blank=True)
    phone_contact = models.CharField(max_length=255, blank=True)
    vanua_dau_soqoni_kina = models.TextField(blank=True)
    veika_dau_qaravi = models.TextField(blank=True)
    vakamacala_tale_eso = models.TextField(blank=True)

    def __str__(self):
        return f"{self.matasiga_levu} ({self.valenilotu or '—'})"

    class Meta:
        db_table = "matasiga_levu"
        verbose_name_plural = "2. Matasiga Levu"
        ordering = ["matasiga_levu"]


class Veitokani(models.Model):
    veitokani = models.CharField(max_length=255, blank=True)
    valenilotu = models.ForeignKey(Valenilotu, on_delete=models.CASCADE, blank=True, null=True)
    liuliu_ni_veitokani = models.CharField(max_length=255, blank=True)
    vunivola_ni_veitokani = models.CharField(max_length=255, blank=True)
    dauniyau_ni_veitokani = models.CharField(max_length=255, blank=True)
    veika_dau_qaravi = models.TextField(blank=True)
    vakamacala_tale_eso = models.TextField(blank=True)

    def __str__(self):
        return f"{self.veitokani or _('Veitokani (new)')} – {self.valenilotu or '—'}"

    class Meta:
        db_table = "veitokani"
        verbose_name_plural = "4. Veitokani"
        ordering = ["veitokani"]


class Lewenilotu(models.Model):
    # Personal / Identification
    yaca_ni_vuvale = models.CharField(max_length=255, blank=True, verbose_name="Yaca ni Vuvale se Vale")
    yaca_ni_vavakoso = models.CharField(max_length=255, blank=True, verbose_name="Yaca ni Vavakoso")
    date_of_birth = models.DateField(null=True, blank=True, verbose_name="Date of Birth")
    tagane_se_yalewa = models.CharField(max_length=10, choices=Gender.choices, blank=True, verbose_name="Tagane se Yalewa")
    phone_contact = models.CharField(max_length=255, blank=True)
    email = models.EmailField(max_length=255, blank=True)
    nona_tikotiko = models.CharField(max_length=255, blank=True, verbose_name="Nona i Tikotiko")

    # Church affiliation
    valenilotu = models.ForeignKey(Valenilotu, on_delete=models.CASCADE, null=True, blank=True, related_name='members')
    matasiga = models.ForeignKey(Matasiga, on_delete=models.SET_NULL, null=True, blank=True, related_name='members')
    matasiga_levu = models.ForeignKey(MatasigaLevu, on_delete=models.SET_NULL, null=True, blank=True, related_name='members')
    mata_i_soqosoqo = models.ForeignKey(Veitokani, on_delete=models.SET_NULL, null=True, blank=True, related_name='members')

    # Baptism & Marriage
    papitaiso = models.CharField(max_length=13, choices=Papitaiso.choices, blank=True)
    date_papitaiso_kina = models.DateField(null=True, blank=True)
    vakamau = models.CharField(max_length=10, choices=Vakamau.choices, blank=True)
    date_vakamau_kina = models.DateField(null=True, blank=True)

    # Church roles & history
    tutu_vakalotu = models.CharField(max_length=10, choices=TutuVakalotu.choices, blank=True)
    date_sigadina_kina = models.DateField(null=True, blank=True)
    tavi_vakalotu = models.CharField(max_length=12, choices=TaviVakalotu.choices, blank=True)
    yabaki_tekivu_kina = models.PositiveIntegerField(null=True, blank=True)
    yabaki_lutu_kina = models.PositiveIntegerField(null=True, blank=True)
    vakamacala_ni_tavivakalotu = models.TextField(null=True, blank=True)

    # Other work / service
    cakacaka_vakalotu = models.CharField(max_length=255, blank=True)
    yabaki_tekivu_cakacaka = models.CharField(max_length=100, blank=True)
    vakamacala_ni_cakacaka = models.TextField(blank=True)
    special_skills = models.CharField(max_length=255, blank=True)

    # Health / status
    veisiko = models.CharField(max_length=20, choices=Veisiko.choices, blank=True)

    # Misc
    vakamacala_tale_eso = models.TextField(blank=True)
    siga_dina_alert_sent = models.BooleanField(default=False, verbose_name="Siga dina alert sent")
    needs_siga_dina_alert = models.BooleanField(default=False, verbose_name="Needs siga dina alert", help_text="Check if this member should receive a Sunday alert")
       
    is_eligible_for_siga_dina = models.BooleanField(
        default=False,
        verbose_name="Eligible for Siga Dina alert",
    )
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        parts = []
        if self.yaca_ni_vavakoso:
            parts.append(self.yaca_ni_vavakoso.strip())
        if self.date_of_birth:
            parts.append(str(self.date_of_birth))
        if self.tutu_vakalotu:
            parts.append(self.get_tutu_vakalotu_display())
        if self.tavi_vakalotu:
            parts.append(self.get_tavi_vakalotu_display())
        return " – ".join(parts) or f"Lewenilotu #{self.pk or 'new'}"
    
    def clean(self):
        # Ensure baptism date is after birth date
        if self.date_of_birth and self.date_papitaiso_kina:
            if self.date_papitaiso_kina < self.date_of_birth:
                raise ValidationError({
                    'date_papitaiso_kina': 'Baptism date cannot be before birth date.'
                })
        
        # Ensure marriage date is after birth date
        if self.date_of_birth and self.date_vakamau_kina:
            if self.date_vakamau_kina < self.date_of_birth:
                raise ValidationError({
                    'date_vakamau_kina': 'Marriage date cannot be before birth date.'
                })
            
    @property
    def age(self):
        if self.date_of_birth:
            from datetime import date
            today = date.today()
            return today.year - self.date_of_birth.year - (
                (today.month, today.day) < (self.date_of_birth.month, self.date_of_birth.day)
            )
        return None
    
    @property
    def full_name(self):
        return f"{self.yaca_ni_vavakoso} {self.yaca_ni_vuvale}".strip()

    class Meta:
        db_table = "lewenilotu"
        verbose_name = "Vavakoso Lewenilotu"
        verbose_name_plural = "1. Lewe ni Lotu"
        ordering = ["yaca_ni_vavakoso"]
        indexes = [
            models.Index(fields=['yaca_ni_vavakoso']),
            models.Index(fields=['valenilotu', 'matasiga']),
            models.Index(fields=['date_of_birth']),
        ]


class Veikaeyaco(models.Model):
    veika_e_yaco = models.CharField(max_length=3, choices=KaEYaco.choices, blank=True)
    veika_tale_eso = models.CharField(max_length=255, blank=True)
    valenilotu = models.ForeignKey(Valenilotu, on_delete=models.CASCADE, null=True, blank=True)
    veika_e_vakayacori = models.TextField(blank=True)
    vakamacala_tale_eso = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        event = self.get_veika_e_yaco_display() if self.veika_e_yaco else "—"
        church = str(self.valenilotu) if self.valenilotu else "—"
        return f"{event} – {church} ({self.created_at:%Y-%m-%d})"

    class Meta:
        db_table = "veika_e_yaco"
        verbose_name_plural = "6. Na Veika e Yaco"
        ordering = ["-created_at"]

 # ══════════════════════════════════════════════════════════════
    # ATTENDANCE SYSTEM
    # ══════════════════════════════════════════════════════════════

class AttendanceSession(models.Model):
    """Track each meeting/service"""
    
    SERVICE_TYPE_CHOICES = [
        
        ('lotu_vunau_mataka', _('Lotu Vunau Mataka')),
        ('lotu_vunau_yakavi', _('Lotu Vunau Yakavi')),
        ('lotu_vunau_vukelulu', _('Lotu Vunau Vukelulu')),
        ('masumasu', _('Masumasu')),
        ('bose_vakarau', _('Bose Vakarau')),
        ('bose_vulavou', _('Bose Vulavou')),
        ('bose_vulatolu', _('Bose Vulatolu')),
        ('matasiga', _('Matasiga')),
        ('wilivola', _('Wilivola')),
        ('jmyf', _('Junior MYF')),
        ('myf', _('Mataveitokani')),       
        ('turaga', _('Soqosoqo Turaga')),
        ('marama', _('Soqosoqo Marama')),
        ('special', _('Special Event')),
    ]
    
    valenilotu = models.ForeignKey('Valenilotu', on_delete=models.CASCADE, related_name='attendance_sessions', verbose_name=_("Valenilotu"))
    service_type = models.CharField(max_length=20, choices=SERVICE_TYPE_CHOICES, verbose_name=_("Soqoni"))
    date = models.DateField(verbose_name=_("Date"))
    time_start = models.TimeField(null=True, blank=True, verbose_name=_("Start Time"))
    time_end = models.TimeField(null=True, blank=True, verbose_name=_("End Time"))
    notes = models.TextField(blank=True, verbose_name=_("Notes"))
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name=_("Recorded By"))
        
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-date', '-time_start']
        verbose_name = _("Attendance Session")
        verbose_name_plural = _("Attendance Sessions")
        unique_together = ['valenilotu', 'service_type', 'date', 'time_start']
    
    def __str__(self):
        return f"{self.valenilotu} - {self.get_service_type_display()} - {self.date}"
    
    @property
    def total_attendance(self):
        return self.attendance_records.count()
    
    @property
    def male_count(self):
        from .models import Gender
        return self.attendance_records.filter(
            member__tagane_se_yalewa=Gender.TAGANE
        ).count()
    
    @property
    def female_count(self):
        from .models import Gender
        return self.attendance_records.filter(
            member__tagane_se_yalewa=Gender.YALEWA
        ).count()
    
    @property
    def children_count(self):
        """Count members under 18"""
        from datetime import date
        eighteen_years_ago = date.today().replace(year=date.today().year - 18)
        return self.attendance_records.filter(
            member__date_of_birth__gt=eighteen_years_ago
        ).count()
    
    @property
    def visitors_count(self):
        return self.visitor_records.count()
    
    def get_attendance_percentage(self):
        """Calculate attendance percentage based on service type"""
        if not self.valenilotu:
            return 0
        
        total_members = 0
        
        # Determine which members to count based on service type
        if self.service_type in ['myf']:
            # Count only MYF members
            total_members = Lewenilotu.objects.filter(
                valenilotu=self.valenilotu,
                mata_i_soqosoqo__veitokani__icontains='MYF'
            ).count()
            
        elif self.service_type in ['jmyf']:
            # Count only Junior MYF members
            total_members = Lewenilotu.objects.filter(
                valenilotu=self.valenilotu,
                mata_i_soqosoqo__veitokani__icontains='Junior MYF'
            ).count()
            
        elif self.service_type == 'siga_tuberi':
            # Count only Sunday School (Wilivola) members
            from datetime import date
            eighteen_years_ago = date.today().replace(year=date.today().year - 18)
            total_members = Lewenilotu.objects.filter(
                valenilotu=self.valenilotu,
                tutu_vakalotu='sigatuberi'
            ).count()
            
        elif self.service_type == 'turaga':
            # Count only men
            total_members = Lewenilotu.objects.filter(
                valenilotu=self.valenilotu,
                tagane_se_yalewa='Tgn'
            ).count()
            
        elif self.service_type == 'marama':
            # Count only women
            total_members = Lewenilotu.objects.filter(
                valenilotu=self.valenilotu,
                tagane_se_yalewa='Ylw'
            ).count()
            
        elif self.service_type in ['siga_dina', 'vavakoso', 'masumasu']:
            # Count all members in the church
            total_members = Lewenilotu.objects.filter(
                valenilotu=self.valenilotu
            ).count()
        
        else:
            # Default: count all members
            total_members = Lewenilotu.objects.filter(
                valenilotu=self.valenilotu
            ).count()
        
        if total_members == 0:
            return 0
        
        attendance_count = self.total_attendance
        percentage = (attendance_count / total_members) * 100
        
        return round(percentage, 1)
    
    def get_total_eligible_members(self):
        """Get total eligible members for this service type"""
        if not self.valenilotu:
            return 0
        
        if self.service_type in ['myf']:
            return Lewenilotu.objects.filter(
                valenilotu=self.valenilotu,
                mata_i_soqosoqo__veitokani__icontains='MYF'
            ).count()
            
        elif self.service_type in ['jmyf']:
            return Lewenilotu.objects.filter(
                valenilotu=self.valenilotu,
                mata_i_soqosoqo__veitokani__icontains='Junior MYF'
            ).count()
            
        elif self.service_type == 'siga_tuberi':
            return Lewenilotu.objects.filter(
                valenilotu=self.valenilotu,
                tutu_vakalotu='sigatuberi'
            ).count()
            
        elif self.service_type == 'turaga':
            return Lewenilotu.objects.filter(
                valenilotu=self.valenilotu,
                tagane_se_yalewa='Tgn'
            ).count()
            
        elif self.service_type == 'marama':
            return Lewenilotu.objects.filter(
                valenilotu=self.valenilotu,
                tagane_se_yalewa='Ylw'
            ).count()
        
        # Default: all members
        return Lewenilotu.objects.filter(
            valenilotu=self.valenilotu
        ).count()


class AttendanceRecord(models.Model):
    """Individual attendance record for members"""
    
    session = models.ForeignKey(
        AttendanceSession,
        on_delete=models.CASCADE,
        related_name='attendance_records',
        verbose_name=_("Session")
    )
    
    member = models.ForeignKey(
        'Lewenilotu',
        on_delete=models.CASCADE,
        related_name='attendance_records',
        verbose_name=_("Member"),
        limit_choices_to={'valenilotu__isnull': False}  # Only show members with a church
    )
    
    check_in_time = models.TimeField(
        null=True,
        blank=True,
        verbose_name=_("Check-in Time")
    )
    
    notes = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Notes")
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['member__yaca_ni_vavakoso']
        verbose_name = _("Attendance Record")
        verbose_name_plural = _("Attendance Records")
        unique_together = ['session', 'member']
    
    def __str__(self):
        return f"{self.member.yaca_ni_vavakoso} - {self.session.date}"


class VisitorRecord(models.Model):
    """Track visitors/guests"""
    
    session = models.ForeignKey(
        AttendanceSession,
        on_delete=models.CASCADE,
        related_name='visitor_records',
        verbose_name=_("Session")
    )
    
    name = models.CharField(
        max_length=255,
        verbose_name=_("Visitor Name")
    )
    
    phone = models.CharField(
        max_length=50,
        blank=True,
        verbose_name=_("Phone Contact")
    )
    
    address = models.CharField(
        max_length=255,
        blank=True,
        verbose_name=_("Address")
    )
    
    notes = models.TextField(
        blank=True,
        verbose_name=_("Notes")
    )
    
    follow_up_needed = models.BooleanField(
        default=True,
        verbose_name=_("Follow-up Needed")
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = _("Visitor Record")
        verbose_name_plural = _("Visitor Records")
    
    def __str__(self):
        return f"{self.name} - {self.session.date}"