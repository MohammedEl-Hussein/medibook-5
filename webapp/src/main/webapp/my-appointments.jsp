<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<fmt:setLocale value="en_US" />
<c:if test="${requestScope.patient == null}">
    <c:redirect url="/my-appointments" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My Appointments - <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/styles.css">
</head>
<body>
<header class="navbar">
    <div class="container navbar-inner">
        <a class="brand" href="${pageContext.request.contextPath}/doctors">
            <span class="brand-mark">+</span>
            <span class="brand-text">
                <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" />
                <span class="brand-sub">Clinic Appointment System</span>
            </span>
        </a>

        <div class="nav-actions">
            <a class="btn btn-ghost btn-sm" href="${pageContext.request.contextPath}/doctors">Doctors</a>
            <a class="btn btn-ghost btn-sm nav-active" href="${pageContext.request.contextPath}/my-appointments">My Appointments</a>
            <a class="btn btn-ghost btn-sm" href="${pageContext.request.contextPath}/doctor">Doctor Dashboard</a>
            <a class="btn btn-secondary btn-sm" href="${pageContext.request.contextPath}/logout">Logout</a>
        </div>
    </div>
</header>

<main class="main-content">
    <div class="container">
        <section class="hero-banner">
            <div>
                <h2 class="hero-greeting">Hello, <c:out value="${patient.name}" /></h2>
                <p class="hero-sub">View your appointment history, reschedule visits, or cancel confirmed bookings.</p>
            </div>
            <a class="btn btn-outline-light" href="${pageContext.request.contextPath}/doctors">+ Book Appointment</a>
        </section>

        <c:if test="${param.cancelled == '1'}">
            <div class="alert alert-success">
                Appointment cancelled. The time slot has been released and your invoice was cancelled.
            </div>
        </c:if>

        <c:if test="${param.rescheduled == '1'}">
            <div class="alert alert-success">
                Appointment rescheduled successfully. Your invoice total remains unchanged.
            </div>
        </c:if>

        <section class="card profile-banner">
            <div>
                <h3 class="card-section-title" style="margin-bottom: 6px;"><c:out value="${patient.name}" /></h3>
                <div class="profile-meta">
                    <c:if test="${not empty patient.email}">
                        <span><c:out value="${patient.email}" /></span>
                    </c:if>
                    <c:if test="${not empty patient.phone}">
                        <span>&middot; <c:out value="${patient.phone}" /></span>
                    </c:if>
                    <span>
                        &middot; Insurance:
                        <span class="badge badge-neutral">
                            <c:out value="${not empty patient.insurancePlanCode ? patient.insurancePlanCode : 'None'}" />
                        </span>
                    </span>
                </div>
            </div>

            <div class="loyalty-box">
                <div class="loyalty-label">
                    Loyalty Progress: <strong><c:out value="${patient.completedVisits}" /> / <c:out value="${loyaltyThreshold}" /></strong> completed visits
                </div>
                <div class="progress-track">
                    <div class="progress-fill" style="width: ${loyaltyProgressPercent}%;"></div>
                </div>
                <div class="loyalty-hint">
                    <c:choose>
                        <c:when test="${visitsRemaining == 0}">
                            <span style="color: var(--success); font-weight: 600;">Unlocked! You get <c:out value="${loyaltyDiscountPercent}" />% off consultation fees.</span>
                        </c:when>
                        <c:otherwise>
                            <c:out value="${visitsRemaining}" /> more completed visit(s) to unlock <c:out value="${loyaltyDiscountPercent}" />% loyalty discount.
                        </c:otherwise>
                    </c:choose>
                </div>
            </div>
        </section>

        <c:choose>
            <c:when test="${empty appointments}">
                <div class="card empty-state">
                    <h3>No appointments yet</h3>
                    <p>You have not booked any appointments yet. Browse our doctors to schedule a visit.</p>
                    <a class="btn btn-primary" href="${pageContext.request.contextPath}/doctors">Browse Doctors</a>
                </div>
            </c:when>
            <c:otherwise>
                <div class="card table-card">
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>#</th>
                                    <th>Doctor &amp; Room</th>
                                    <th>Date &amp; Time</th>
                                    <th>Reason</th>
                                    <th>Amount</th>
                                    <th>Status</th>
                                    <th>Actions</th>
                                </tr>
                            </thead>
                            <tbody>
                                <c:forEach var="appt" items="${appointments}">
                                    <tr>
                                        <td><strong>#<c:out value="${appt.appointmentId}" /></strong></td>
                                        <td>
                                            <div class="cell-primary">
                                                <c:choose>
                                                    <c:when test="${not empty appt.doctorName}">
                                                        <c:out value="${appt.doctorName}" />
                                                    </c:when>
                                                    <c:otherwise>
                                                        Doctor #<c:out value="${appt.doctorId}" />
                                                    </c:otherwise>
                                                </c:choose>
                                            </div>
                                            <div class="cell-secondary">
                                                <c:if test="${not empty appt.doctorSpecialty}">
                                                    <c:out value="${appt.doctorSpecialty}" /> &middot;
                                                </c:if>
                                                <c:if test="${not empty appt.room}">
                                                    Room <c:out value="${appt.room}" />
                                                </c:if>
                                            </div>
                                        </td>
                                        <td>
                                            <c:choose>
                                                <c:when test="${not empty appt.slotDate}">
                                                    <div class="cell-primary"><c:out value="${appt.slotDate}" /></div>
                                                    <div class="cell-secondary"><c:out value="${appt.startTime}" /></div>
                                                </c:when>
                                                <c:otherwise>
                                                    Slot #<c:out value="${appt.slotId}" />
                                                </c:otherwise>
                                            </c:choose>
                                        </td>
                                        <td class="reason-cell">
                                            <c:out value="${not empty appt.reason ? appt.reason : '-'}" />
                                        </td>
                                        <td>
                                            <c:choose>
                                                <c:when test="${appt.invoiceTotal != null}">
                                                    <strong>
                                                        <fmt:formatNumber value="${appt.invoiceTotal}" type="number"
                                                                          minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP
                                                    </strong>
                                                </c:when>
                                                <c:otherwise>
                                                    <span class="cell-secondary">&mdash;</span>
                                                </c:otherwise>
                                            </c:choose>
                                        </td>
                                        <td>
                                            <c:choose>
                                                <c:when test="${appt.status eq 'CONFIRMED'}">
                                                    <span class="badge badge-confirmed">CONFIRMED</span>
                                                </c:when>
                                                <c:when test="${appt.status eq 'COMPLETED'}">
                                                    <span class="badge badge-available">COMPLETED</span>
                                                </c:when>
                                                <c:when test="${appt.status eq 'CANCELLED'}">
                                                    <span class="badge badge-cancelled">CANCELLED</span>
                                                </c:when>
                                                <c:otherwise>
                                                    <span class="badge badge-neutral"><c:out value="${appt.status}" /></span>
                                                </c:otherwise>
                                            </c:choose>
                                        </td>
                                        <td>
                                            <c:choose>
                                                <c:when test="${appt.status eq 'CONFIRMED'}">
                                                    <div class="table-actions">
                                                        <a class="btn btn-secondary btn-sm"
                                                           href="${pageContext.request.contextPath}/reschedule?appointment_id=${appt.appointmentId}">
                                                            Reschedule
                                                        </a>
                                                        <form class="inline-form" method="post" action="${pageContext.request.contextPath}/cancel"
                                                              onsubmit="return confirm('Cancel appointment #${appt.appointmentId}?');">
                                                            <input type="hidden" name="appointment_id" value="${appt.appointmentId}">
                                                            <button type="submit" class="btn btn-danger btn-sm">Cancel</button>
                                                        </form>
                                                    </div>
                                                </c:when>
                                                <c:otherwise>
                                                    <span class="cell-secondary">&mdash;</span>
                                                </c:otherwise>
                                            </c:choose>
                                        </td>
                                    </tr>
                                </c:forEach>
                            </tbody>
                        </table>
                    </div>
                </div>
            </c:otherwise>
        </c:choose>
    </div>
</main>

<footer class="footer">
    <div class="container footer-inner">
        <span><c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></span>
        <span>IS434 Service-Oriented Architecture</span>
    </div>
</footer>
</body>
</html>
