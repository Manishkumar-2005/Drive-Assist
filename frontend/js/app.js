// DriveAssist - Frontend Application Logic

// Configuration
const SUPABASE_URL = 'https://hkztmhypkbzsolxkjrvt.supabase.co';
const SUPABASE_ANON_KEY = 'eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImhrenRtaHlwa2J6c29seGtqcnZ0Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODMzODc0MzUsImV4cCI6MjA5ODk2MzQzNX0.ld3yj8E-pPPJF0uBcv6VOtgMx5EsW6ZtiqSGmp_Guuc';

// State
let currentUser = null;
let currentUserType = null;
let authToken = null;

// Initialize Supabase client
const supabase = window.supabase ? window.supabase.createClient(SUPABASE_URL, SUPABASE_ANON_KEY) : null;

// ==================== UTILITY FUNCTIONS ====================

function showPage(pageId) {
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    const page = document.getElementById('page-' + pageId);
    if (page) {
        page.classList.add('active');
        window.scrollTo(0, 0);
    }

    // Load data based on page
    if (pageId === 'user-dashboard') loadUserDashboard();
    else if (pageId === 'driver-dashboard') loadDriverDashboard();
    else if (pageId === 'admin-dashboard') loadAdminDashboard();
    else if (pageId === 'user-profile') loadUserProfile();
    else if (pageId === 'driver-profile') loadDriverProfile();
    else if (pageId === 'user-book') initBookingForm();
}

function scrollToSection(sectionId) {
    showPage('home');
    setTimeout(() => {
        document.getElementById(sectionId)?.scrollIntoView({ behavior: 'smooth' });
    }, 100);
}

function showToast(title, message, type = 'info') {
    const toast = document.getElementById('toastNotification');
    document.getElementById('toastTitle').textContent = title;
    document.getElementById('toastMessage').textContent = message;

    toast.classList.remove('bg-success', 'bg-danger', 'bg-warning', 'bg-info');
    switch(type) {
        case 'success': toast.classList.add('bg-success'); break;
        case 'error': toast.classList.add('bg-danger'); break;
        case 'warning': toast.classList.add('bg-warning'); break;
        default: toast.classList.add('bg-info');
    }

    new bootstrap.Toast(toast).show();
}

function showLoading() {
    document.getElementById('loadingOverlay').classList.remove('d-none');
}

function hideLoading() {
    document.getElementById('loadingOverlay').classList.add('d-none');
}

function formatDate(dateStr) {
    if (!dateStr) return '-';
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-IN', { day: '2-digit', month: 'short', year: 'numeric' });
}

function formatTime(timeStr) {
    if (!timeStr) return '';
    const [h, m] = timeStr.split(':');
    const hour = parseInt(h);
    return `${hour > 12 ? hour - 12 : hour}:${m} ${hour >= 12 ? 'PM' : 'AM'}`;
}

function generateId() {
    return 'xxxx-xxxx-xxxx'.replace(/x/g, () => Math.floor(Math.random() * 16).toString(16));
}

// ==================== AUTH FUNCTIONS ====================

function updateNavigation(userType) {
    document.getElementById('authButtons').classList.add('d-none');
    document.getElementById('userMenu').classList.add('d-none');
    document.getElementById('driverMenu').classList.add('d-none');
    document.getElementById('adminMenu').classList.add('d-none');

    if (userType === 'user') {
        document.getElementById('userMenu').classList.remove('d-none');
        document.getElementById('userName').textContent = currentUser?.name || 'User';
    } else if (userType === 'driver') {
        document.getElementById('driverMenu').classList.remove('d-none');
        document.getElementById('driverName').textContent = currentUser?.name || 'Driver';
    } else if (userType === 'admin') {
        document.getElementById('adminMenu').classList.remove('d-none');
    }
}

function logout() {
    currentUser = null;
    currentUserType = null;
    authToken = null;
    localStorage.removeItem('drivassist_user');
    localStorage.removeItem('drivassist_token');
    localStorage.removeItem('drivassist_user_type');

    document.getElementById('authButtons').classList.remove('d-none');
    document.getElementById('userMenu').classList.add('d-none');
    document.getElementById('driverMenu').classList.add('d-none');
    document.getElementById('adminMenu').classList.add('d-none');

    showToast('Logged Out', 'You have been logged out successfully', 'success');
    showPage('home');
}

function checkAuth() {
    const savedUser = localStorage.getItem('drivassist_user');
    const savedToken = localStorage.getItem('drivassist_token');
    const savedType = localStorage.getItem('drivassist_user_type');

    if (savedUser && savedToken) {
        currentUser = JSON.parse(savedUser);
        authToken = savedToken;
        currentUserType = savedType;
        updateNavigation(savedType);
        return true;
    }
    return false;
}

async function userLogin(event) {
    event.preventDefault();
    showLoading();

    const form = event.target;
    const email = form.email.value;
    const password = form.password.value;

    try {
        const { data, error } = await supabase
            .from('users')
            .select('*')
            .eq('email', email)
            .single();

        if (error || !data) {
            showToast('Error', 'Invalid email or password', 'error');
            hideLoading();
            return;
        }

        // Simple password check (in production, use proper hashing)
        if (data.password !== password) {
            showToast('Error', 'Invalid email or password', 'error');
            hideLoading();
            return;
        }

        if (!data.is_active) {
            showToast('Error', 'Account is deactivated', 'error');
            hideLoading();
            return;
        }

        currentUser = data;
        currentUserType = 'user';
        authToken = generateId();

        localStorage.setItem('drivassist_user', JSON.stringify(data));
        localStorage.setItem('drivassist_token', authToken);
        localStorage.setItem('drivassist_user_type', 'user');

        updateNavigation('user');
        showToast('Welcome!', 'Login successful', 'success');
        showPage('user-dashboard');

    } catch (err) {
        showToast('Error', 'Login failed. Please try again.', 'error');
    }

    hideLoading();
}

async function userRegister(event) {
    event.preventDefault();
    showLoading();

    const form = event.target;
    const password = form.password.value;
    const confirmPassword = form.confirmPassword.value;

    if (password !== confirmPassword) {
        showToast('Error', 'Passwords do not match', 'error');
        hideLoading();
        return;
    }

    const userData = {
        name: form.name.value,
        email: form.email.value,
        phone: form.phone.value,
        password: password,
        address: form.address?.value || '',
        is_active: true,
        created_at: new Date().toISOString()
    };

    try {
        // Check if email exists
        const { data: existing } = await supabase
            .from('users')
            .select('id')
            .eq('email', userData.email)
            .single();

        if (existing) {
            showToast('Error', 'Email already registered', 'error');
            hideLoading();
            return;
        }

        const { data, error } = await supabase
            .from('users')
            .insert([userData])
            .select()
            .single();

        if (error) throw error;

        currentUser = data;
        currentUserType = 'user';
        authToken = generateId();

        localStorage.setItem('drivassist_user', JSON.stringify(data));
        localStorage.setItem('drivassist_token', authToken);
        localStorage.setItem('drivassist_user_type', 'user');

        updateNavigation('user');
        showToast('Success', 'Account created successfully!', 'success');
        showPage('user-dashboard');

    } catch (err) {
        showToast('Error', 'Registration failed. Please try again.', 'error');
    }

    hideLoading();
}

async function driverLogin(event) {
    event.preventDefault();
    showLoading();

    const form = event.target;
    const email = form.email.value;
    const password = form.password.value;

    try {
        const { data, error } = await supabase
            .from('drivers')
            .select('*')
            .eq('email', email)
            .single();

        if (error || !data) {
            showToast('Error', 'Invalid email or password', 'error');
            hideLoading();
            return;
        }

        if (data.password !== password) {
            showToast('Error', 'Invalid email or password', 'error');
            hideLoading();
            return;
        }

        if (!data.is_active) {
            showToast('Error', 'Account is suspended or deactivated', 'error');
            hideLoading();
            return;
        }

        currentUser = data;
        currentUserType = 'driver';
        authToken = generateId();

        localStorage.setItem('drivassist_user', JSON.stringify(data));
        localStorage.setItem('drivassist_token', authToken);
        localStorage.setItem('drivassist_user_type', 'driver');

        updateNavigation('driver');
        showToast('Welcome!', 'Login successful', 'success');
        showPage('driver-dashboard');

    } catch (err) {
        showToast('Error', 'Login failed. Please try again.', 'error');
    }

    hideLoading();
}

async function driverRegister(event) {
    event.preventDefault();
    showLoading();

    const form = event.target;

    if (form.password.value !== form.confirmPassword.value) {
        showToast('Error', 'Passwords do not match', 'error');
        hideLoading();
        return;
    }

    const driverData = {
        name: form.name.value,
        email: form.email.value,
        phone: form.phone.value,
        password: form.password.value,
        license_number: form.license_number.value,
        vehicle_type: form.vehicle_type.value,
        vehicle_number: form.vehicle_number.value,
        service_area: form.service_area.value,
        status: 'offline',
        is_active: true,
        rating: 0,
        total_rides: 0,
        total_earnings: 0,
        created_at: new Date().toISOString()
    };

    try {
        const { data: existing } = await supabase
            .from('drivers')
            .select('id')
            .eq('email', driverData.email)
            .single();

        if (existing) {
            showToast('Error', 'Email already registered', 'error');
            hideLoading();
            return;
        }

        const { data, error } = await supabase
            .from('drivers')
            .insert([driverData])
            .select()
            .single();

        if (error) throw error;

        currentUser = data;
        currentUserType = 'driver';
        authToken = generateId();

        localStorage.setItem('drivassist_user', JSON.stringify(data));
        localStorage.setItem('drivassist_token', authToken);
        localStorage.setItem('drivassist_user_type', 'driver');

        updateNavigation('driver');
        showToast('Success', 'Driver registration successful!', 'success');
        showPage('driver-dashboard');

    } catch (err) {
        showToast('Error', 'Registration failed. Please try again.', 'error');
    }

    hideLoading();
}

async function adminLogin(event) {
    event.preventDefault();
    showLoading();

    const form = event.target;
    const email = form.email.value;
    const password = form.password.value;

    try {
        const { data, error } = await supabase
            .from('admins')
            .select('*')
            .eq('email', email)
            .single();

        if (error || !data) {
            showToast('Error', 'Invalid credentials', 'error');
            hideLoading();
            return;
        }

        if (data.password !== password) {
            showToast('Error', 'Invalid credentials', 'error');
            hideLoading();
            return;
        }

        currentUser = data;
        currentUserType = 'admin';
        authToken = generateId();

        localStorage.setItem('drivassist_user', JSON.stringify(data));
        localStorage.setItem('drivassist_token', authToken);
        localStorage.setItem('drivassist_user_type', 'admin');

        updateNavigation('admin');
        showToast('Welcome Admin!', 'Login successful', 'success');
        showPage('admin-dashboard');

    } catch (err) {
        showToast('Error', 'Login failed', 'error');
    }

    hideLoading();
}

// ==================== USER FUNCTIONS ====================

async function loadUserDashboard() {
    if (!currentUser) return;

    document.getElementById('userDashboardName').textContent = currentUser.name;

    try {
        const { data: bookings } = await supabase
            .from('bookings')
            .select('*')
            .eq('user_id', currentUser.id)
            .order('created_at', { ascending: false });

        // Update stats
        const total = bookings?.length || 0;
        const completed = bookings?.filter(b => b.status === 'payment_completed' || b.status === 'ride_completed').length || 0;
        const pending = bookings?.filter(b => ['pending', 'driver_assigned', 'accepted', 'driver_arriving'].includes(b.status)).length || 0;
        const cancelled = bookings?.filter(b => b.status === 'cancelled').length || 0;

        document.getElementById('userTotalBookings').textContent = total;
        document.getElementById('userCompletedRides').textContent = completed;
        document.getElementById('userPendingRides').textContent = pending;
        document.getElementById('userCancelledRides').textContent = cancelled;

        // Display bookings
        const listEl = document.getElementById('userBookingsList');
        if (!bookings || bookings.length === 0) {
            listEl.innerHTML = '<p class="text-muted text-center py-4">No bookings yet. Book a driver to get started!</p>';
        } else {
            listEl.innerHTML = bookings.slice(0, 5).map(booking => `
                <div class="booking-item" onclick="viewBookingDetails('${booking.id}')">
                    <div>
                        <strong>${booking.pickup_location}</strong>
                        <i class="bi bi-arrow-right mx-2"></i>
                        <strong>${booking.drop_location}</strong>
                        <br><small class="text-muted">${formatDate(booking.booking_date)} at ${formatTime(booking.booking_time)}</small>
                    </div>
                    <span class="booking-status status-${booking.status.replace('_', '-')}">${booking.status.replace('_', ' ')}</span>
                </div>
            `).join('');
        }

        // Load notifications
        const { data: notifications } = await supabase
            .from('notifications')
            .select('*')
            .eq('user_id', currentUser.id)
            .order('created_at', { ascending: false })
            .limit(5);

        const notifEl = document.getElementById('userNotificationsList');
        if (!notifications || notifications.length === 0) {
            notifEl.innerHTML = '<p class="text-muted text-center py-4">No notifications</p>';
        } else {
            notifEl.innerHTML = notifications.map(n => `
                <div class="notification-item ${n.is_read ? '' : 'unread'}">
                    <strong>${n.title}</strong>
                    <p class="mb-0 small">${n.message}</p>
                    <small class="text-muted">${formatDate(n.created_at)}</small>
                </div>
            `).join('');
        }

    } catch (err) {
        console.error('Error loading dashboard:', err);
    }
}

function initBookingForm() {
    const form = document.getElementById('bookingForm');
    if (form) {
        form.reset();
        const dateInput = form.querySelector('[name="booking_date"]');
        const timeInput = form.querySelector('[name="booking_time"]');

        if (dateInput) {
            const today = new Date().toISOString().split('T')[0];
            dateInput.min = today;
            dateInput.value = today;
        }
        if (timeInput) {
            const now = new Date();
            timeInput.value = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`;
        }
    }
}

function setQuickTime(option) {
    const dateInput = document.querySelector('[name="booking_date"]');
    const timeInput = document.querySelector('[name="booking_time"]');

    const now = new Date();

    if (option === 'now') {
        dateInput.value = now.toISOString().split('T')[0];
        timeInput.value = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`;
    } else if (option === '1h') {
        now.setHours(now.getHours() + 1);
        dateInput.value = now.toISOString().split('T')[0];
        timeInput.value = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`;
    } else if (option === '2h') {
        now.setHours(now.getHours() + 2);
        dateInput.value = now.toISOString().split('T')[0];
        timeInput.value = `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`;
    } else if (option === 'tomorrow') {
        now.setDate(now.getDate() + 1);
        dateInput.value = now.toISOString().split('T')[0];
        timeInput.value = '09:00';
    }
}

async function createBooking(event) {
    event.preventDefault();

    if (!currentUser) {
        showToast('Error', 'Please login to book a driver', 'error');
        showPage('user-login');
        return;
    }

    showLoading();

    const form = event.target;
    const bookingData = {
        user_id: currentUser.id,
        pickup_location: form.pickup_location.value,
        drop_location: form.drop_location.value,
        booking_date: form.booking_date.value,
        booking_time: form.booking_time.value,
        booking_purpose: form.booking_purpose.value,
        vehicle_type: form.vehicle_type.value,
        additional_notes: form.additional_notes?.value || '',
        status: 'pending',
        otp: Math.floor(1000 + Math.random() * 9000).toString(),
        created_at: new Date().toISOString()
    };

    try {
        // Find available drivers
        const { data: drivers } = await supabase
            .from('drivers')
            .select('*')
            .eq('status', 'available')
            .eq('is_active', true)
            .eq('vehicle_type', bookingData.vehicle_type)
            .limit(10);

        let assignedDriver = null;

        if (drivers && drivers.length > 0) {
            // Assign the highest rated driver
            assignedDriver = drivers.sort((a, b) => (b.rating || 0) - (a.rating || 0))[0];
            bookingData.driver_id = assignedDriver.id;
            bookingData.status = 'driver_assigned';
        }

        // Create booking
        const { data: booking, error } = await supabase
            .from('bookings')
            .insert([bookingData])
            .select()
            .single();

        if (error) throw error;

        // Update driver status if assigned
        if (assignedDriver) {
            await supabase
                .from('drivers')
                .update({ status: 'busy' })
                .eq('id', assignedDriver.id);

            // Create notification for driver
            await supabase
                .from('notifications')
                .insert([{
                    driver_id: assignedDriver.id,
                    title: 'New Ride Assigned',
                    message: `You have a new ride from ${bookingData.pickup_location} to ${bookingData.drop_location}`,
                    type: 'ride_assigned',
                    created_at: new Date().toISOString()
                }]);

            showToast('Success', `Driver assigned! ${assignedDriver.name} will contact you shortly.`, 'success');
        } else {
            showToast('Info', 'No drivers available. We will assign one soon.', 'warning');
        }

        showPage('user-dashboard');

    } catch (err) {
        console.error('Booking error:', err);
        showToast('Error', 'Failed to create booking. Please try again.', 'error');
    }

    hideLoading();
}

async function viewBookingDetails(bookingId) {
    showLoading();

    try {
        const { data: booking } = await supabase
            .from('bookings')
            .select('*')
            .eq('id', bookingId)
            .single();

        if (!booking) {
            showToast('Error', 'Booking not found', 'error');
            hideLoading();
            return;
        }

        let driverInfo = '';
        if (booking.driver_id) {
            const { data: driver } = await supabase
                .from('drivers')
                .select('*')
                .eq('id', booking.driver_id)
                .single();

            if (driver) {
                driverInfo = `
                    <div class="card mb-3">
                        <div class="card-body">
                            <h6><i class="bi bi-person-circle me-2"></i>Driver Details</h6>
                            <p><strong>Name:</strong> ${driver.name}</p>
                            <p><strong>Phone:</strong> ${driver.phone}</p>
                            <p><strong>Vehicle:</strong> ${driver.vehicle_type} - ${driver.vehicle_number}</p>
                            <p><strong>Rating:</strong> <i class="bi bi-star-fill text-warning"></i> ${driver.rating || 0}</p>
                        </div>
                    </div>
                `;
            }
        }

        const contentEl = document.getElementById('bookingDetailsContent');
        contentEl.innerHTML = `
            <div class="row">
                <div class="col-md-6">
                    <p><strong><i class="bi bi-geo-alt me-2"></i>Pickup:</strong> ${booking.pickup_location}</p>
                    <p><strong><i class="bi bi-geo-alt-fill me-2"></i>Drop:</strong> ${booking.drop_location}</p>
                </div>
                <div class="col-md-6">
                    <p><strong><i class="bi bi-calendar me-2"></i>Date:</strong> ${formatDate(booking.booking_date)}</p>
                    <p><strong><i class="bi bi-clock me-2"></i>Time:</strong> ${formatTime(booking.booking_time)}</p>
                </div>
            </div>
            <hr>
            <div class="row">
                <div class="col-md-6">
                    <p><strong>Purpose:</strong> ${booking.booking_purpose}</p>
                    <p><strong>Vehicle Type:</strong> ${booking.vehicle_type}</p>
                </div>
                <div class="col-md-6">
                    <p><strong>Status:</strong> <span class="booking-status status-${booking.status.replace('_', '-')}">${booking.status.replace('_', ' ')}</span></p>
                    <p><strong>OTP:</strong> <code class="fs-5">${booking.otp}</code></p>
                </div>
            </div>
            ${booking.additional_notes ? `<p><strong>Notes:</strong> ${booking.additional_notes}</p>` : ''}
            <hr>
            ${driverInfo}
            ${booking.status === 'ride_completed' || booking.status === 'payment_completed' ? `
                <button class="btn btn-gradient w-100" onclick="showPaymentModal('${booking.id}')">
                    <i class="bi bi-credit-card me-2"></i>Make Payment
                </button>
            ` : ''}
        `;

        const footerEl = document.getElementById('bookingDetailsFooter');

        if (['pending', 'driver_assigned', 'accepted'].includes(booking.status)) {
            footerEl.innerHTML = `
                <button class="btn btn-danger" onclick="cancelBooking('${booking.id}')">
                    <i class="bi bi-x-circle me-2"></i>Cancel Booking
                </button>
                <button class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
            `;
        } else {
            footerEl.innerHTML = `<button class="btn btn-secondary" data-bs-dismiss="modal">Close</button>`;
        }

        new bootstrap.Modal(document.getElementById('bookingDetailsModal')).show();

    } catch (err) {
        showToast('Error', 'Failed to load booking details', 'error');
    }

    hideLoading();
}

async function cancelBooking(bookingId) {
    if (!confirm('Are you sure you want to cancel this booking?')) return;

    showLoading();

    try {
        const { data: booking } = await supabase
            .from('bookings')
            .select('*')
            .eq('id', bookingId)
            .single();

        if (booking.driver_id) {
            // Free up the driver
            await supabase
                .from('drivers')
                .update({ status: 'available' })
                .eq('id', booking.driver_id);
        }

        await supabase
            .from('bookings')
            .update({ status: 'cancelled' })
            .eq('id', bookingId);

        showToast('Success', 'Booking cancelled successfully', 'success');
        bootstrap.Modal.getInstance(document.getElementById('bookingDetailsModal'))?.hide();
        loadUserDashboard();

    } catch (err) {
        showToast('Error', 'Failed to cancel booking', 'error');
    }

    hideLoading();
}

async function loadUserProfile() {
    if (!currentUser) return;

    document.getElementById('userProfileName').textContent = currentUser.name;
    document.getElementById('userProfileEmail').textContent = currentUser.email;

    const form = document.getElementById('userProfileForm');
    form.name.value = currentUser.name || '';
    form.phone.value = currentUser.phone || '';
    form.address.value = currentUser.address || '';
}

async function updateUserProfile(event) {
    event.preventDefault();
    showLoading();

    const form = event.target;
    const updates = {
        name: form.name.value,
        phone: form.phone.value,
        address: form.address.value
    };

    try {
        const { data, error } = await supabase
            .from('users')
            .update(updates)
            .eq('id', currentUser.id)
            .select()
            .single();

        if (error) throw error;

        currentUser = data;
        localStorage.setItem('drivassist_user', JSON.stringify(data));

        showToast('Success', 'Profile updated successfully', 'success');
        loadUserProfile();

    } catch (err) {
        showToast('Error', 'Failed to update profile', 'error');
    }

    hideLoading();
}

// ==================== DRIVER FUNCTIONS ====================

async function loadDriverDashboard() {
    if (!currentUser) return;

    document.getElementById('driverDashboardName').textContent = currentUser.name;
    document.getElementById('driverStatusSelect').value = currentUser.status || 'offline';

    try {
        // Load assigned rides
        const { data: assignedRides } = await supabase
            .from('bookings')
            .select('*')
            .eq('driver_id', currentUser.id)
            .in('status', ['driver_assigned', 'accepted', 'driver_arriving', 'ride_started'])
            .order('created_at', { ascending: true });

        // Load completed rides for stats
        const { data: allRides } = await supabase
            .from('bookings')
            .select('*')
            .eq('driver_id', currentUser.id);

        const completedRides = allRides?.filter(b => b.status === 'payment_completed' || b.status === 'ride_completed') || [];
        const todayRides = completedRides.filter(r => r.created_at?.startsWith(new Date().toISOString().split('T')[0]));
        const todayEarnings = todayRides.reduce((sum, r) => sum + (r.total_amount || 0) * 0.8, 0);

        document.getElementById('driverEarnings').textContent = `₹${todayEarnings.toFixed(0)}`;
        document.getElementById('driverTotalRides').textContent = completedRides.length;
        document.getElementById('driverRating').textContent = (currentUser.rating || 0).toFixed(1);
        document.getElementById('driverAssignedRides').textContent = assignedRides?.length || 0;

        // Display assigned rides
        const listEl = document.getElementById('driverAssignedList');
        if (!assignedRides || assignedRides.length === 0) {
            listEl.innerHTML = '<p class="text-muted text-center py-4">No assigned rides</p>';
        } else {
            listEl.innerHTML = assignedRides.map(ride => `
                <div class="booking-item">
                    <div>
                        <strong>${ride.pickup_location}</strong>
                        <i class="bi bi-arrow-right mx-2"></i>
                        <strong>${ride.drop_location}</strong>
                        <br><small class="text-muted">${formatDate(ride.booking_date)} at ${formatTime(ride.booking_time)}</small>
                        <br><small>OTP: <strong>${ride.otp}</strong></small>
                    </div>
                    <div class="ride-actions">
                        ${ride.status === 'driver_assigned' ? `
                            <button class="btn btn-success btn-sm" onclick='handleRideAction("${ride.id}", "accept")'>
                                <i class="bi bi-check"></i> Accept
                            </button>
                            <button class="btn btn-danger btn-sm" onclick='handleRideAction("${ride.id}", "reject")'>
                                <i class="bi bi-x"></i> Reject
                            </button>
                        ` : ''}
                        ${ride.status === 'accepted' ? `
                            <button class="btn btn-primary btn-sm" onclick='handleRideAction("${ride.id}", "arriving")'>
                                <i class="bi bi-car-front"></i> Arriving
                            </button>
                        ` : ''}
                        ${ride.status === 'driver_arriving' ? `
                            <button class="btn btn-info btn-sm" onclick='handleRideAction("${ride.id}", "start")'>
                                <i class="bi bi-play-fill"></i> Start Ride
                            </button>
                        ` : ''}
                        ${ride.status === 'ride_started' ? `
                            <button class="btn btn-success btn-sm" onclick='handleRideAction("${ride.id}", "complete")'>
                                <i class="bi bi-check-circle"></i> Complete
                            </button>
                        ` : ''}
                        <span class="booking-status status-${ride.status.replace('_', '-')}">${ride.status.replace('_', ' ')}</span>
                    </div>
                </div>
            `).join('');
        }

        // Load notifications
        const { data: notifications } = await supabase
            .from('notifications')
            .select('*')
            .eq('driver_id', currentUser.id)
            .order('created_at', { ascending: false })
            .limit(5);

        const notifEl = document.getElementById('driverNotificationsList');
        if (!notifications || notifications.length === 0) {
            notifEl.innerHTML = '<p class="text-muted text-center py-4">No notifications</p>';
        } else {
            notifEl.innerHTML = notifications.map(n => `
                <div class="notification-item ${n.is_read ? '' : 'unread'}">
                    <strong>${n.title}</strong>
                    <p class="mb-0 small">${n.message}</p>
                    <small class="text-muted">${formatDate(n.created_at)}</small>
                </div>
            `).join('');
        }

    } catch (err) {
        console.error('Error loading driver dashboard:', err);
    }
}

async function updateDriverStatus() {
    const status = document.getElementById('driverStatusSelect').value;

    try {
        const { data, error } = await supabase
            .from('drivers')
            .update({ status: status })
            .eq('id', currentUser.id)
            .select()
            .single();

        if (error) throw error;

        currentUser = data;
        localStorage.setItem('drivassist_user', JSON.stringify(data));
        showToast('Success', `Status updated to ${status}`, 'success');

    } catch (err) {
        showToast('Error', 'Failed to update status', 'error');
    }
}

async function handleRideAction(bookingId, action) {
    showLoading();

    try {
        const { data: booking } = await supabase
            .from('bookings')
            .select('*')
            .eq('id', bookingId)
            .single();

        if (!booking) {
            showToast('Error', 'Booking not found', 'error');
            hideLoading();
            return;
        }

        let newStatus = booking.status;
        let notificationData = null;

        switch (action) {
            case 'accept':
                newStatus = 'accepted';
                notificationData = {
                    user_id: booking.user_id,
                    title: 'Driver Accepted',
                    message: 'Your driver has accepted the ride and is on the way!',
                    type: 'ride_accepted',
                    created_at: new Date().toISOString()
                };
                break;
            case 'reject':
                // Find next available driver
                const { data: nextDriver } = await supabase
                    .from('drivers')
                    .select('*')
                    .eq('status', 'available')
                    .eq('is_active', true)
                    .neq('id', currentUser.id)
                    .limit(1);

                if (nextDriver && nextDriver.length > 0) {
                    await supabase
                        .from('bookings')
                        .update({ driver_id: nextDriver[0].id, status: 'driver_assigned' })
                        .eq('id', bookingId);

                    await supabase
                        .from('drivers')
                        .update({ status: 'busy' })
                        .eq('id', nextDriver[0].id);

                    await supabase
                        .from('notifications')
                        .insert([{
                            driver_id: nextDriver[0].id,
                            title: 'New Ride Assigned',
                            message: `You have a new ride from ${booking.pickup_location}`,
                            type: 'ride_assigned',
                            created_at: new Date().toISOString()
                        }]);
                } else {
                    await supabase
                        .from('bookings')
                        .update({ status: 'pending', driver_id: null })
                        .eq('id', bookingId);

                    await supabase
                        .from('notifications')
                        .insert([{
                            user_id: booking.user_id,
                            title: 'No Driver Available',
                            message: 'No drivers are currently available. Please try again later.',
                            type: 'no_driver',
                            created_at: new Date().toISOString()
                        }]);
                }

                // Set driver offline
                await supabase
                    .from('drivers')
                    .update({ status: 'offline' })
                    .eq('id', currentUser.id);

                currentUser.status = 'offline';
                localStorage.setItem('drivassist_user', JSON.stringify(currentUser));

                showToast('Info', 'Ride rejected', 'info');
                loadDriverDashboard();
                hideLoading();
                return;

            case 'arriving':
                newStatus = 'driver_arriving';
                notificationData = {
                    user_id: booking.user_id,
                    title: 'Driver Arriving',
                    message: 'Your driver is arriving at your location!',
                    type: 'driver_arriving',
                    created_at: new Date().toISOString()
                };
                break;
            case 'start':
                const otp = prompt('Enter OTP from passenger:');
                if (otp !== booking.otp) {
                    showToast('Error', 'Invalid OTP', 'error');
                    hideLoading();
                    return;
                }
                newStatus = 'ride_started';
                notificationData = {
                    user_id: booking.user_id,
                    title: 'Ride Started',
                    message: 'Your ride has begun!',
                    type: 'ride_started',
                    created_at: new Date().toISOString()
                };
                break;
            case 'complete':
                const distance = parseFloat(prompt('Enter distance (km):', '10')) || 10;
                const amount = distance * 15; // ₹15 per km
                newStatus = 'ride_completed';

                await supabase
                    .from('bookings')
                    .update({
                        status: newStatus,
                        distance: distance,
                        total_amount: amount,
                        completed_at: new Date().toISOString()
                    })
                    .eq('id', bookingId);

                // Update driver stats
                await supabase
                    .from('drivers')
                    .update({
                        status: 'available',
                        total_rides: (currentUser.total_rides || 0) + 1,
                        total_earnings: (currentUser.total_earnings || 0) + amount * 0.8
                    })
                    .eq('id', currentUser.id);

                currentUser.status = 'available';
                currentUser.total_rides = (currentUser.total_rides || 0) + 1;
                currentUser.total_earnings = (currentUser.total_earnings || 0) + amount * 0.8;
                localStorage.setItem('drivassist_user', JSON.stringify(currentUser));

                notificationData = {
                    user_id: booking.user_id,
                    title: 'Ride Completed',
                    message: `Your ride is complete. Amount: ₹${amount}`,
                    type: 'ride_completed',
                    created_at: new Date().toISOString()
                };
                break;
        }

        if (newStatus !== 'ride_completed') {
            await supabase
                .from('bookings')
                .update({ status: newStatus })
                .eq('id', bookingId);
        }

        if (notificationData) {
            await supabase
                .from('notifications')
                .insert([notificationData]);
        }

        showToast('Success', `Ride ${action}ed successfully`, 'success');
        loadDriverDashboard();

    } catch (err) {
        console.error('Ride action error:', err);
        showToast('Error', 'Failed to perform action', 'error');
    }

    hideLoading();
}

async function loadDriverProfile() {
    if (!currentUser) return;

    document.getElementById('driverProfileName').textContent = currentUser.name;
    document.getElementById('driverProfileEmail').textContent = currentUser.email;
    document.getElementById('driverProfileStatus').textContent = currentUser.status || 'offline';

    const form = document.getElementById('driverProfileForm');
    form.name.value = currentUser.name || '';
    form.phone.value = currentUser.phone || '';
    form.license_number.value = currentUser.license_number || '';
    form.vehicle_number.value = currentUser.vehicle_number || '';
    form.vehicle_type.value = currentUser.vehicle_type || 'sedan';
    form.service_area.value = currentUser.service_area || '';
    form.address.value = currentUser.address || '';
}

async function updateDriverProfile(event) {
    event.preventDefault();
    showLoading();

    const form = event.target;
    const updates = {
        name: form.name.value,
        phone: form.phone.value,
        license_number: form.license_number.value,
        vehicle_number: form.vehicle_number.value,
        vehicle_type: form.vehicle_type.value,
        service_area: form.service_area.value,
        address: form.address.value
    };

    try {
        const { data, error } = await supabase
            .from('drivers')
            .update(updates)
            .eq('id', currentUser.id)
            .select()
            .single();

        if (error) throw error;

        currentUser = data;
        localStorage.setItem('drivassist_user', JSON.stringify(data));

        showToast('Success', 'Profile updated successfully', 'success');
        loadDriverProfile();

    } catch (err) {
        showToast('Error', 'Failed to update profile', 'error');
    }

    hideLoading();
}

// ==================== ADMIN FUNCTIONS ====================

async function loadAdminDashboard() {
    try {
        // Get stats
        const { data: users } = await supabase.from('users').select('id');
        const { data: drivers } = await supabase.from('drivers').select('id, status');
        const { data: bookings } = await supabase.from('bookings').select('id, status, total_amount');
        const { data: payments } = await supabase.from('payments').select('amount, status');

        const activeDrivers = drivers?.filter(d => d.status === 'available').length || 0;
        const busyDrivers = drivers?.filter(d => d.status === 'busy').length || 0;
        const completed = bookings?.filter(b => b.status === 'payment_completed' || b.status === 'ride_completed') || [];
        const revenue = payments?.filter(p => p.status === 'completed').reduce((sum, p) => sum + (p.amount || 0), 0) || 0;

        document.getElementById('adminTotalUsers').textContent = users?.length || 0;
        document.getElementById('adminTotalDrivers').textContent = drivers?.length || 0;
        document.getElementById('adminTotalBookings').textContent = bookings?.length || 0;
        document.getElementById('adminRevenue').textContent = `₹${revenue}`;
        document.getElementById('adminActiveDrivers').textContent = activeDrivers;
        document.getElementById('adminBusyDrivers').textContent = busyDrivers;
        document.getElementById('adminCompletedRides').textContent = completed.length;

        // Load recent users
        loadAdminData('users', 'adminUsersList', 5);
        loadAdminData('drivers', 'adminDriversList', 5);
        loadAdminData('bookings', 'adminBookingsTable', 10);

    } catch (err) {
        console.error('Error loading admin dashboard:', err);
    }
}

async function loadAdminData(table, elementId, limit) {
    try {
        const { data } = await supabase
            .from(table)
            .select('*')
            .order('created_at', { ascending: false })
            .limit(limit);

        if (elementId === 'adminUsersList') {
            const el = document.getElementById(elementId);
            el.innerHTML = (data || []).map(item => `
                <div class="admin-item">
                    <span><strong>${item.name}</strong> (${item.email})</span>
                    <span class="badge ${item.is_active ? 'bg-success' : 'bg-danger'}">${item.is_active ? 'Active' : 'Inactive'}</span>
                </div>
            `).join('');
        } else if (elementId === 'adminDriversList') {
            const el = document.getElementById(elementId);
            el.innerHTML = (data || []).map(item => `
                <div class="admin-item">
                    <span><strong>${item.name}</strong> (${item.email})</span>
                    <div>
                        <span class="badge bg-${item.status === 'available' ? 'success' : item.status === 'busy' ? 'warning' : 'secondary'}">${item.status}</span>
                        <button class="btn btn-sm btn-outline-light ms-2" onclick="toggleDriverStatus('${item.id}', ${item.is_active})">
                            ${item.is_active ? 'Suspend' : 'Activate'}
                        </button>
                    </div>
                </div>
            `).join('');
        } else if (elementId === 'adminBookingsTable') {
            const tbody = document.querySelector(`#${elementId} tbody`);
            if (tbody) {
                tbody.innerHTML = (data || []).map(item => `
                    <tr>
                        <td>${item.id.slice(0, 8)}...</td>
                        <td>${item.user_id?.slice(0, 8) || '-'}...</td>
                        <td>${item.driver_id?.slice(0, 8) || '-'}</td>
                        <td>${item.pickup_location?.slice(0, 20)}...</td>
                        <td><span class="booking-status status-${item.status?.replace('_', '-')}">${item.status?.replace('_', ' ')}</span></td>
                        <td>
                            <button class="btn btn-sm btn-outline-light" onclick="viewBookingDetails('${item.id}')">View</button>
                        </td>
                    </tr>
                `).join('');
            }
        }
    } catch (err) {
        console.error('Error loading admin data:', err);
    }
}

async function loadAdminUsers() {
    await loadAdminData('users', 'adminUsersList', 50);
}

async function loadAdminDrivers() {
    await loadAdminData('drivers', 'adminDriversList', 50);
}

async function loadAdminBookings() {
    await loadAdminData('bookings', 'adminBookingsTable', 50);
}

async function toggleDriverStatus(driverId, currentStatus) {
    if (!confirm(currentStatus ? 'Suspend this driver?' : 'Activate this driver?')) return;

    try {
        await supabase
            .from('drivers')
            .update({ is_active: !currentStatus, status: currentStatus ? 'offline' : 'available' })
            .eq('id', driverId);

        showToast('Success', `Driver ${currentStatus ? 'suspended' : 'activated'}`, 'success');
        loadAdminDashboard();

    } catch (err) {
        showToast('Error', 'Failed to update driver status', 'error');
    }
}

// ==================== CONTACT FORM ====================

async function submitContact(event) {
    event.preventDefault();
    showLoading();

    const form = event.target;

    // In production, this would send to an API
    setTimeout(() => {
        showToast('Success', 'Thank you for your message! We will contact you soon.', 'success');
        form.reset();
        hideLoading();
    }, 500);
}

// ==================== INITIALIZE ====================

document.addEventListener('DOMContentLoaded', function() {
    // Check scroll for navbar
    window.addEventListener('scroll', () => {
        const nav = document.getElementById('mainNav');
        if (window.scrollY > 50) {
            nav.classList.add('scrolled');
        } else {
            nav.classList.remove('scrolled');
        }
    });

    // Check authentication
    if (checkAuth()) {
        // Redirect to appropriate dashboard
        if (currentUserType === 'user') {
            // showPage('user-dashboard');
        } else if (currentUserType === 'driver') {
            // showPage('driver-dashboard');
        } else if (currentUserType === 'admin') {
            // showPage('admin-dashboard');
        }
    }

    // Create default admin if not exists
    createDefaultAdmin();
});

async function createDefaultAdmin() {
    try {
        const { data: existingAdmin } = await supabase
            .from('admins')
            .select('id')
            .limit(1);

        if (!existingAdmin || existingAdmin.length === 0) {
            await supabase
                .from('admins')
                .insert([{
                    name: 'Admin',
                    email: 'admin@drivassist.com',
                    password: 'admin123',
                    is_superuser: true,
                    created_at: new Date().toISOString()
                }]);
        }
    } catch (err) {
        console.log('Admin check:', err);
    }
}
