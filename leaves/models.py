# leaves/models.py
from django.db import models
from django.contrib.auth.models import User
from django.urls import reverse

class LeaveRequest(models.Model):
    STATUS_CHOICES = [
        ('P', 'Pending'),
        ('A', 'Approved'),
        ('R', 'Rejected'),
    ]

    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='leave_requests')
    reason = models.TextField()
    status = models.CharField(max_length=1, choices=STATUS_CHOICES, default='P')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # optionally add start_date and end_date if needed
    # start_date = models.DateField(null=True, blank=True)
    # end_date = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.employee.username} — {self.get_status_display()}"

    def get_absolute_url(self):
        return reverse('leaves:leave-detail', args=[str(self.pk)])
