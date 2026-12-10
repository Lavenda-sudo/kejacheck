# Create your models here.

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Avg


class Building(models.Model):
    HOUSE_TYPE_CHOICES = [
        ('hostel', 'Student Hostel'),
        ('bedsitter', 'Bedsitter / Studio'),
        ('one_br', '1 Bedroom'),
        ('two_br_plus', '2+ Bedrooms'),
        ('mixed', 'Mixed Units'),
    ]

    WATER_SOURCE_CHOICES = [
        ('city', 'City / County Water'),
        ('borehole', 'Borehole (Salty / Hard)'),
        ('both', 'Both City & Borehole'),
        ('unknown', 'Not Sure'),
    ]

    name = models.CharField(max_length=150)
    area = models.CharField(max_length=100, help_text="e.g., Roysambu, Kahawa Sukari, Rongai")
    landmark = models.CharField(max_length=150, blank=True, help_text="e.g., Near Quickmart")
    house_type = models.CharField(max_length=20, choices=HOUSE_TYPE_CHOICES, default='mixed')
    water_source = models.CharField(max_length=20, choices=WATER_SOURCE_CHOICES, default='unknown')
    typical_rent = models.PositiveIntegerField(help_text="Approximate monthly rent in KES")
    photo = models.ImageField(upload_to='building_photos/', blank=True, null=True)
    is_sold_out = models.BooleanField(default=False)
    added_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    saved_by = models.ManyToManyField(User, related_name='saved_buildings', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.area})"

    def average_score(self):
        reviews = self.reviews.all()
        if not reviews.exists():
            return None
        totals = [
            (r.water_rating + r.security_rating + r.noise_rating + r.deposit_rating) / 4
            for r in reviews
        ]
        return round(sum(totals) / len(totals), 1)

    def avg_water(self):
        val = self.reviews.aggregate(Avg('water_rating'))['water_rating__avg']
        return round(val, 1) if val else 0

    def avg_security(self):
        val = self.reviews.aggregate(Avg('security_rating'))['security_rating__avg']
        return round(val, 1) if val else 0

    def avg_noise(self):
        val = self.reviews.aggregate(Avg('noise_rating'))['noise_rating__avg']
        return round(val, 1) if val else 0

    def avg_deposit(self):
        val = self.reviews.aggregate(Avg('deposit_rating'))['deposit_rating__avg']
        return round(val, 1) if val else 0

    def _metric_color(self, val):
        if not val:
            return 'secondary'
        if val >= 4.0:
            return 'success'
        if val >= 2.5:
            return 'warning'
        return 'danger'

    def score_color(self):
        return self._metric_color(self.average_score())

    def score_label(self):
        avg = self.average_score()
        if avg is None:
            return 'New'
        if avg >= 4.0:
            return 'Trusted'
        if avg >= 2.5:
            return 'Mixed'
        return 'Caution'

    def water_color(self):
        return self._metric_color(self.avg_water())

    def security_color(self):
        return self._metric_color(self.avg_security())

    def noise_color(self):
        return self._metric_color(self.avg_noise())

    def deposit_color(self):
        return self._metric_color(self.avg_deposit())


class TenantReview(models.Model):
    RATING_VALIDATORS = [MinValueValidator(1), MaxValueValidator(5)]

    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='reviews')
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    stay_year = models.CharField(max_length=20, help_text="e.g., 2024 - Present")

    # The "Big 4" Truth Scores (1 = Terrible, 5 = Great)
    water_rating = models.PositiveSmallIntegerField(validators=RATING_VALIDATORS)
    security_rating = models.PositiveSmallIntegerField(validators=RATING_VALIDATORS)
    noise_rating = models.PositiveSmallIntegerField(validators=RATING_VALIDATORS, help_text="5 = Very Quiet, 1 = Very Noisy")
    deposit_rating = models.PositiveSmallIntegerField(validators=RATING_VALIDATORS, help_text="5 = Refunded Fairly, 1 = Kept Deposit")

    # Real Costs & Red Flags
    actual_monthly_cost = models.PositiveIntegerField(help_text="Total paid monthly (Rent + Water/Garbage/Security)")
    flag_water_shortage = models.BooleanField(default=False, verbose_name="Frequent Water Shortage")
    flag_hidden_fees = models.BooleanField(default=False, verbose_name="Hidden Service Fees")
    flag_deposit_issues = models.BooleanField(default=False, verbose_name="Deposit Refund Issues")
    flag_viewing_scam = models.BooleanField(default=False, verbose_name="Sketchy Viewing Fees")
    flag_bad_wifi = models.BooleanField(default=False, verbose_name="Poor Wi-Fi / Network")

    pros = models.TextField(help_text="What was good about living here?")
    cons = models.TextField(help_text="What should future tenants watch out for?")
    helpful_votes = models.ManyToManyField(User, related_name='helpful_reviews', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Review for {self.building.name} ({self.stay_year})"


class BuildingQuestion(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='questions')
    asked_by = models.ForeignKey(User, on_delete=models.CASCADE)
    question_text = models.CharField(max_length=300)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.question_text


class BuildingAnswer(models.Model):
    question = models.ForeignKey(BuildingQuestion, on_delete=models.CASCADE, related_name='answers')
    answered_by = models.ForeignKey(User, on_delete=models.CASCADE)
    answer_text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

class AdminNotification(models.Model):
    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.message

class ContactMessage(models.Model):
        name = models.CharField(max_length=100)
        email = models.EmailField()
        subject = models.CharField(max_length=150)
        message = models.TextField()
        created_at = models.DateTimeField(auto_now_add=True)

        class Meta:
            ordering = ['-created_at']

        def __str__(self):
            return f"{self.subject} - {self.name}"

class VerificationRequest(models.Model):
    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Paid', 'Paid'),
        ('Failed', 'Failed'),
    ]

    building = models.ForeignKey(Building, on_delete=models.CASCADE, related_name='verifications')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    phone_number = models.CharField(max_length=15)
    amount = models.PositiveIntegerField(default=1000)
    checkout_request_id = models.CharField(max_length=100, blank=True)
    mpesa_receipt = models.CharField(max_length=50, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.building.name} - {self.phone_number} ({self.status})"




