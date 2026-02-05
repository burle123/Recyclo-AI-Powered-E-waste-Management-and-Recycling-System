from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta

from accounts.models import (
    Account, ClientProfile, CollectorProfile, VendorDetails
)
from client.models import PhotoPost
from collector.models import CollectorAssign
from vendor.models import VendorAssignment, EwasteReport


# =======================
# HELPER FUNCTION
# =======================
def get_timeline_title(status):
    return {
        "pending": "Pending Assignment",
        "in_progress": "Collection In Progress",
        "completed": "Order Completed",
    }.get(status, "Unknown Status")


# =======================
# ADMIN DASHBOARD
# =======================
@login_required
def admin_dashboard(request):
    # =======================
    # USER COUNTS
    # =======================
    total_accounts = Account.objects.count()
    active_accounts = Account.objects.filter(is_active=True).count()

    total_clients = Account.objects.filter(is_client=True).count()
    total_collectors = Account.objects.filter(is_collector=True).count()
    total_vendors = Account.objects.filter(is_vendor=True).count()

    # =======================
    # PHOTO POSTS / ORDERS
    # =======================
    total_photo_posts = PhotoPost.objects.count()

    orders = PhotoPost.objects.all().order_by("-created_at")

    total_orders = orders.count()
    pending_orders = orders.filter(status="pending").count()
    in_progress_orders = orders.filter(status="in_progress").count()
    completed_orders = orders.filter(status="completed").count()

    orders_data = []
    for order in orders:
        if order.status == "pending":
            progress = 25
        elif order.status == "in_progress":
            progress = 60
        elif order.status == "completed":
            progress = 100
        else:
            progress = 0

        orders_data.append({
            "id": order.id,
            "client_email": order.user.email,
            "status": order.status,
            "created_at": order.created_at,
            "progress": progress,
        })

    # =======================
    # RECENT ACTIVITY (24 HRS)
    # =======================
    yesterday = timezone.now() - timedelta(days=1)
    recent_photo_posts = PhotoPost.objects.filter(
        created_at__gte=yesterday
    ).count()

    recent_actions = [
        {
            "description": f"{post.user.email} created PhotoPost #{post.id}",
            "timestamp": post.created_at,
            "action_type": "create",
        }
        for post in PhotoPost.objects.order_by("-created_at")[:10]
    ]

    # =======================
    # PROFILES
    # =======================
    client_profiles_count = ClientProfile.objects.count()
    collector_profiles_count = CollectorProfile.objects.count()
    vendor_profiles_count = VendorDetails.objects.count()

    # =======================
    # ASSIGNMENTS & REPORTS
    # =======================
    collector_assignments_count = CollectorAssign.objects.count()
    vendor_assignments_count = VendorAssignment.objects.count()
    ewaste_reports_count = EwasteReport.objects.count()

    # =======================
    # TIMELINE
    # =======================
    timeline_events = []
    for order in orders[:10]:
        timeline_events.append({
            "type": order.status,
            "title": get_timeline_title(order.status),
            "description": f"Order #{order.id} by {order.user.email}",
            "timestamp": order.created_at,
        })

    # =======================
    # CONTEXT
    # =======================
    context = {
        # Users
        "total_accounts": total_accounts,
        "active_accounts": active_accounts,
        "total_clients": total_clients,
        "total_collectors": total_collectors,
        "total_vendors": total_vendors,

        # Orders
        "total_orders": total_orders,
        "pending_orders": pending_orders,
        "in_progress_orders": in_progress_orders,
        "completed_orders": completed_orders,
        "orders": orders_data,

        # Profiles
        "client_profiles_count": client_profiles_count,
        "collector_profiles_count": collector_profiles_count,
        "vendor_profiles_count": vendor_profiles_count,

        # Assignments & Reports
        "collector_assignments_count": collector_assignments_count,
        "vendor_assignments_count": vendor_assignments_count,
        "ewaste_reports_count": ewaste_reports_count,

        # Activity
        "recent_photo_posts": recent_photo_posts,
        "recent_actions": recent_actions,
        "timeline_events": timeline_events,
    }

    return render(request, "admin/dashboard.html", context)
