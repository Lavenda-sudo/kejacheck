from django.shortcuts import render

# Create your views here.

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .mpesa import initiate_stk_push, query_stk_status, format_phone


from .models import Building, TenantReview, BuildingQuestion, AdminNotification, ContactMessage, VerificationRequest
from .forms import BuildingForm, TenantReviewForm, QuestionForm, AnswerForm, SignUpForm, ContactForm


def home(request):
    query = request.GET.get('q', '').strip()
    house_type = request.GET.get('type', '').strip()
    available_only = request.GET.get('available', '').strip()
    sort_by = request.GET.get('sort', 'newest').strip()

    buildings = Building.objects.all()

    if query:
        buildings = buildings.filter(
            Q(name__icontains=query) |
            Q(area__icontains=query) |
            Q(landmark__icontains=query)
        )

    if house_type:
        buildings = buildings.filter(house_type=house_type)

    if available_only == '1':
        buildings = buildings.filter(is_sold_out=False)

    if sort_by == 'rent_low':
        buildings = buildings.order_by('typical_rent')
    elif sort_by == 'rent_high':
        buildings = buildings.order_by('-typical_rent')
    elif sort_by == 'top_rated':
        buildings = sorted(buildings, key=lambda b: b.average_score() or 0, reverse=True)
    else:
        buildings = buildings.order_by('-created_at')

    context = {
        'buildings': buildings,
        'query': query,
        'selected_type': house_type,
        'available_only': available_only,
        'sort_by': sort_by,
        'house_types': Building.HOUSE_TYPE_CHOICES,
    }
    return render(request, 'rentals/home.html', context)


def building_detail(request, pk):
    building = get_object_or_404(Building, pk=pk)
    reviews = building.reviews.all()
    questions = building.questions.prefetch_related('answers').order_by('-created_at')

    red_flags = {
        'Frequent Water Shortage': reviews.filter(flag_water_shortage=True).count(),
        'Hidden Service Fees': reviews.filter(flag_hidden_fees=True).count(),
        'Deposit Refund Issues': reviews.filter(flag_deposit_issues=True).count(),
        'Sketchy Viewing Fees': reviews.filter(flag_viewing_scam=True).count(),
        'Poor Wi-Fi / Network': reviews.filter(flag_bad_wifi=True).count(),
    }
    # Keep only flags that have at least 1 report
    active_flags = {k: v for k, v in red_flags.items() if v > 0}

    context = {
        'building': building,
        'reviews': reviews,
        'questions': questions,
        'active_flags': active_flags,
        'question_form': QuestionForm(),
        'answer_form': AnswerForm(),
    }
    return render(request, 'rentals/building_detail.html', context)


@login_required
def add_building(request):
    if request.method == 'POST':
        form = BuildingForm(request.POST, request.FILES)
        if form.is_valid():
            building = form.save(commit=False)
            building.added_by = request.user
            building.save()

            # Notify admin/owner
            AdminNotification.objects.create(
                building=building,
                message=f"New rental posted: {building.name} ({building.area}) by {request.user.username}"
            )

            messages.success(request, f"{building.name} added! Now you can leave the first tenant review.")
            return redirect('building_detail', pk=building.pk)
    else:
        form = BuildingForm()

    return render(request, 'rentals/add_building.html', {'form': form})


@login_required
def add_review(request, pk):
    building = get_object_or_404(Building, pk=pk)

    if request.method == 'POST':
        form = TenantReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.building = building
            review.author = request.user
            review.save()
            messages.success(request, "Thank you! Your anonymous review is now live.")
            return redirect('building_detail', pk=building.pk)
    else:
        form = TenantReviewForm()

    return render(request, 'rentals/add_review.html', {'form': form, 'building': building})


@login_required
def toggle_helpful(request, review_id):
    review = get_object_or_404(TenantReview, pk=review_id)
    if request.method == 'POST':
        if request.user in review.helpful_votes.all():
            review.helpful_votes.remove(request.user)
        else:
            review.helpful_votes.add(request.user)
    return redirect('building_detail', pk=review.building.pk)

@login_required
def toggle_save(request, pk):
    building = get_object_or_404(Building, pk=pk)
    if request.method == 'POST':
        if request.user in building.saved_by.all():
            building.saved_by.remove(request.user)
            messages.info(request, f"Removed {building.name} from your Saved Kejas.")
        else:
            building.saved_by.add(request.user)
            messages.success(request, f"Saved {building.name} to your shortlist!")
    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
    if next_url:
        return redirect(next_url)
    return redirect('building_detail', pk=building.pk)


@login_required
def saved_buildings(request):
    buildings = request.user.saved_buildings.all().order_by('-created_at')
    return render(request, 'rentals/saved_buildings.html', {'buildings': buildings})


@login_required
def add_question(request, pk):
    building = get_object_or_404(Building, pk=pk)
    if request.method == 'POST':
        form = QuestionForm(request.POST)
        if form.is_valid():
            q = form.save(commit=False)
            q.building = building
            q.asked_by = request.user
            q.save()
            messages.success(request, "Question posted!")
    return redirect('building_detail', pk=building.pk)


@login_required
def add_answer(request, question_id):
    question = get_object_or_404(BuildingQuestion, pk=question_id)
    if request.method == 'POST':
        form = AnswerForm(request.POST)
        if form.is_valid():
            ans = form.save(commit=False)
            ans.question = question
            ans.answered_by = request.user
            ans.save()
            messages.success(request, "Answer posted!")
    return redirect('building_detail', pk=question.building.pk)


def signup_view(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to KejaCheck!")
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'rentals/signup.html', {'form': form})

@login_required
def edit_building(request, pk):
    building = get_object_or_404(Building, pk=pk)
    if building.added_by != request.user and not request.user.is_superuser:
        messages.error(request, "You can only edit buildings you added.")
        return redirect('building_detail', pk=building.pk)

    if request.method == 'POST':
        form = BuildingForm(request.POST, request.FILES, instance=building)
        if form.is_valid():
            form.save()
            messages.success(request, f"{building.name} updated!")
            return redirect('building_detail', pk=building.pk)
    else:
        form = BuildingForm(instance=building)

    return render(request, 'rentals/add_building.html', {'form': form, 'building': building, 'is_edit': True})


@login_required
def delete_building(request, pk):
    building = get_object_or_404(Building, pk=pk)
    if building.added_by != request.user and not request.user.is_superuser:
        messages.error(request, "You can only delete buildings you added.")
        return redirect('building_detail', pk=building.pk)

    if request.method == 'POST':
        name = building.name
        building.delete()
        messages.info(request, f"{name} has been deleted.")
        return redirect('home')
    return redirect('building_detail', pk=building.pk)


@login_required
def edit_review(request, review_id):
    review = get_object_or_404(TenantReview, pk=review_id)
    if review.author != request.user and not request.user.is_superuser:
        messages.error(request, "You can only edit your own reviews.")
        return redirect('building_detail', pk=review.building.pk)

    if request.method == 'POST':
        form = TenantReviewForm(request.POST, instance=review)
        if form.is_valid():
            form.save()
            messages.success(request, "Your review has been updated!")
            return redirect('building_detail', pk=review.building.pk)
    else:
        form = TenantReviewForm(instance=review)

    return render(request, 'rentals/add_review.html', {'form': form, 'building': review.building, 'is_edit': True})


@login_required
def delete_review(request, review_id):
    review = get_object_or_404(TenantReview, pk=review_id)
    if review.author != request.user and not request.user.is_superuser:
        messages.error(request, "You can only delete your own reviews.")
        return redirect('building_detail', pk=review.building.pk)

    building_pk = review.building.pk
    if request.method == 'POST':
        review.delete()
        messages.info(request, "Review deleted.")
    return redirect('building_detail', pk=building_pk)

@login_required
def toggle_sold_out(request, pk):
    building = get_object_or_404(Building, pk=pk)
    if building.added_by != request.user and not request.user.is_superuser:
        messages.error(request, "Only the owner or admin can change availability.")
        return redirect('building_detail', pk=building.pk)

    if request.method == 'POST':
        building.is_sold_out = not building.is_sold_out
        building.save()
        if building.is_sold_out:
            messages.warning(request, f"{building.name} is now marked as SOLD OUT.")
        else:
            messages.success(request, f"{building.name} is now marked as Available.")

    next_url = request.POST.get('next') or request.META.get('HTTP_REFERER')
    if next_url:
        return redirect(next_url)
    return redirect('building_detail', pk=building.pk)


@login_required
def owner_dashboard(request):
    if not request.user.is_superuser:
        messages.error(request, "Private area: Admin access only.")
        return redirect('home')

    notifications = AdminNotification.objects.all()[:20]
    unread_count = AdminNotification.objects.filter(is_read=False).count()
    buildings = Building.objects.all().order_by('-created_at')
    contact_messages = ContactMessage.objects.all()[:15]

    context = {
        'notifications': notifications,
        'unread_count': unread_count,
        'buildings': buildings,
        'contact_messages': contact_messages,
        'total_buildings': buildings.count(),
        'sold_out_count': buildings.filter(is_sold_out=True).count(),
        'total_reviews': TenantReview.objects.count(),
    }
    return render(request, 'rentals/owner_dashboard.html', context)


@login_required
def mark_notification_read(request, notif_id):
    if not (request.user.is_superuser or request.user.is_staff):
        return redirect('home')
    if request.method == 'POST':
        notif = get_object_or_404(AdminNotification, pk=notif_id)
        notif.is_read = True
        notif.save()
    return redirect('owner_dashboard')


@login_required
def mark_all_notifications_read(request):
    if not (request.user.is_superuser or request.user.is_staff):
        return redirect('home')
    if request.method == 'POST':
        AdminNotification.objects.filter(is_read=False).update(is_read=True)
        messages.success(request, "All notifications marked as read.")
    return redirect('owner_dashboard')

def about_view(request):
    return render(request, 'rentals/about.html')


def contact_view(request):
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Thank you! Your message has been sent to the KejaCheck team.")
            return redirect('contact')
    else:
        form = ContactForm()
    return render(request, 'rentals/contact.html', {'form': form})


def privacy_view(request):
    return render(request, 'rentals/privacy.html')

@login_required
def request_precheck(request, pk):
    building = get_object_or_404(Building, pk=pk)

    if request.method == 'POST':
        phone = request.POST.get('phone', '').strip()
        if not phone:
            messages.error(request, "Please enter your M-Pesa phone number.")
            return redirect('request_precheck', pk=pk)

        formatted_phone = format_phone(phone)
        try:
            response = initiate_stk_push(
                phone=formatted_phone,
                amount=1000,
                account_ref=f"KEJA{building.pk}",
                description="KejaCheck PreCheck"
            )
        except Exception as e:
            messages.error(request, f"Could not reach M-Pesa: {e}")
            return redirect('request_precheck', pk=pk)

        if response.get('ResponseCode') == '0':
            v_req = VerificationRequest.objects.create(
                building=building,
                user=request.user,
                phone_number=formatted_phone,
                amount=1000,
                checkout_request_id=response.get('CheckoutRequestID', ''),
                status='Pending'
            )
            messages.success(request, "STK Push sent! Check your phone and enter your M-Pesa PIN.")
            return redirect('precheck_status', req_id=v_req.pk)
        else:
            err = response.get('errorMessage') or response.get('ResponseDescription') or 'STK Push failed.'
            messages.error(request, f"M-Pesa Error: {err}")

    return render(request, 'rentals/precheck_request.html', {'building': building})


@login_required
def precheck_status(request, req_id):
    v_req = get_object_or_404(VerificationRequest, pk=req_id, user=request.user)

    if request.method == 'POST' and v_req.status == 'Pending':
        try:
            res = query_stk_status(v_req.checkout_request_id)
            result_code = str(res.get('ResultCode', ''))
            if result_code == '0':
                v_req.status = 'Paid'
                v_req.save()
                AdminNotification.objects.create(
                    building=v_req.building,
                    message=f"PAID Pre-Check (KES 1000) for {v_req.building.name} by {request.user.username} ({v_req.phone_number})"
                )
                messages.success(request, "Payment confirmed! Admin has been notified to verify this building.")
            elif result_code in ['1032', '1037', '1', '2001']:
                v_req.status = 'Failed'
                v_req.save()
                messages.warning(request, res.get('ResultDesc', 'Payment was cancelled or failed.'))
            else:
                messages.info(request, "Payment is still processing. Wait a few seconds and check again.")
        except Exception as e:
            messages.error(request, f"Status check failed: {e}")

    return render(request, 'rentals/precheck_status.html', {'v_req': v_req})


@csrf_exempt
def mpesa_callback(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            stk = data.get('Body', {}).get('stkCallback', {})
            checkout_id = stk.get('CheckoutRequestID', '')
            result_code = stk.get('ResultCode')

            v_req = VerificationRequest.objects.filter(checkout_request_id=checkout_id).first()
            if v_req:
                if result_code == 0:
                    items = stk.get('CallbackMetadata', {}).get('Item', [])
                    receipt = next((i.get('Value') for i in items if i.get('Name') == 'MpesaReceiptNumber'), '')
                    v_req.status = 'Paid'
                    v_req.mpesa_receipt = str(receipt)
                    v_req.save()
                    AdminNotification.objects.create(
                        building=v_req.building,
                        message=f"PAID Pre-Check (KES 1000) for {v_req.building.name} - Receipt {receipt}"
                    )
                else:
                    v_req.status = 'Failed'
                    v_req.save()
        except Exception:
            pass
    return JsonResponse({'ResultCode': 0, 'ResultDesc': 'Accepted'})