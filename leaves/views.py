# leaves/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse_lazy
from django.views import generic
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.contrib.auth import views as auth_views
from .models import LeaveRequest
from .forms import RegisterForm, LeaveRequestForm, LeaveStatusForm

def home(request):
    return render(request, 'leaves/home.html')

def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('leaves:leave-list')
    else:
        form = RegisterForm()
    return render(request, 'leaves/register.html', {'form': form})

# ListView: staff sees all requests, employees see their own
class LeaveListView(LoginRequiredMixin, generic.ListView):
    model = LeaveRequest
    template_name = 'leaves/leave_list.html'
    context_object_name = 'leaves'
    paginate_by = 10

    def get_queryset(self):
        user = self.request.user
        if user.is_staff or user.is_superuser:
            return LeaveRequest.objects.all()
        return LeaveRequest.objects.filter(employee=user)

# Detail view: employee can view own, staff can view any, superuser can view any
class LeaveDetailView(LoginRequiredMixin, UserPassesTestMixin, generic.DetailView):
    model = LeaveRequest
    template_name = 'leaves/leave_detail.html'
    context_object_name = 'leave'

    def test_func(self):
        leave = self.get_object()
        user = self.request.user
        return user == leave.employee or user.is_staff or user.is_superuser

# Create: employee creates a leave request. staff/superuser can also create on behalf later if desired
class LeaveCreateView(LoginRequiredMixin, generic.CreateView):
    model = LeaveRequest
    form_class = LeaveRequestForm
    template_name = 'leaves/leave_form.html'

    def form_valid(self, form):
        form.instance.employee = self.request.user
        return super().form_valid(form)

# Update: only owner can edit if status pending; staff can update status (approve/reject) using a separate view
class LeaveUpdateView(LoginRequiredMixin, UserPassesTestMixin, generic.UpdateView):
    model = LeaveRequest
    form_class = LeaveRequestForm
    template_name = 'leaves/leave_form.html'

    def test_func(self):
        leave = self.get_object()
        user = self.request.user
        # employee can edit only their own pending requests
        if user == leave.employee and leave.status == 'P':
            return True
        # staff or superuser can edit reason (optional) — allow staff to edit any
        if user.is_staff or user.is_superuser:
            return True
        return False

# Delete: owner can delete their own (pending), superuser can delete any; staff cannot delete (unless you want)
class LeaveDeleteView(LoginRequiredMixin, UserPassesTestMixin, generic.DeleteView):
    model = LeaveRequest
    template_name = 'leaves/leave_confirm_delete.html'
    success_url = reverse_lazy('leaves:leave-list')

    def test_func(self):
        leave = self.get_object()
        user = self.request.user
        # superuser can delete any
        if user.is_superuser:
            return True
        # owner can delete their own pending requests
        return user == leave.employee and leave.status == 'P'

# Staff view: update status (approve/reject)
class LeaveStatusUpdateView(LoginRequiredMixin, UserPassesTestMixin, generic.UpdateView):
    model = LeaveRequest
    form_class = LeaveStatusForm
    template_name = 'leaves/leave_form.html'  # reuse form template; it will show status select

    def test_func(self):
        # only staff or superuser can update status
        return self.request.user.is_staff or self.request.user.is_superuser

    def get_success_url(self):
        return reverse_lazy('leaves:leave-detail', kwargs={'pk': self.object.pk})
