<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<fmt:setLocale value="en_US" />
<c:if test="${requestScope.confirmation == null}">
    <c:redirect url="/doctors" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Booking Confirmed - <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></title>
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
        <div class="confirm-wrapper">
            <h2 class="page-greeting" style="text-align: center;">Hello, <c:out value="${sessionScope.patient_name}" /></h2>

            <div class="card card-elevated auth-card">
                <div class="confirm-header">
                    <div class="confirm-icon">&#10003;</div>
                    <h1 class="page-title" style="font-size: 1.6rem;">Appointment Confirmed</h1>
                    <p class="page-subtitle">Your visit at <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /> has been booked.</p>
                </div>

                <c:if test="${confirmation.notification eq 'FAILED'}">
                    <div class="alert alert-warning">
                        Your appointment is confirmed, but the confirmation notification could not be sent right now (<strong>FAILED</strong>).
                    </div>
                </c:if>

                <div class="summary-list">
                    <div class="summary-row">
                        <span class="label">Appointment Number</span>
                        <span class="value">#<c:out value="${confirmation.appointmentId}" /></span>
                    </div>
                    <div class="summary-row">
                        <span class="label">Status</span>
                        <span class="value"><span class="badge badge-confirmed"><c:out value="${confirmation.status}" /></span></span>
                    </div>
                    <c:if test="${confirmation.doctor != null}">
                        <div class="summary-row">
                            <span class="label">Doctor</span>
                            <span class="value"><c:out value="${confirmation.doctor.name}" /></span>
                        </div>
                        <div class="summary-row">
                            <span class="label">Room</span>
                            <span class="value"><c:out value="${confirmation.doctor.room}" /></span>
                        </div>
                    </c:if>
                    <c:if test="${confirmation.slot != null}">
                        <div class="summary-row">
                            <span class="label">Date</span>
                            <span class="value"><c:out value="${confirmation.slot.slotDate}" /></span>
                        </div>
                        <div class="summary-row">
                            <span class="label">Time</span>
                            <span class="value"><c:out value="${confirmation.slot.startTime}" /></span>
                        </div>
                    </c:if>
                    <c:if test="${not empty reason}">
                        <div class="summary-row">
                            <span class="label">Reason</span>
                            <span class="value"><c:out value="${reason}" /></span>
                        </div>
                    </c:if>
                    <div class="summary-row">
                        <span class="label">Notification Status</span>
                        <span class="value">
                            <c:choose>
                                <c:when test="${confirmation.notification eq 'SENT'}">
                                    <span class="badge badge-available">SENT</span>
                                </c:when>
                                <c:otherwise>
                                    <span class="badge badge-warning">
                                        <c:out value="${not empty confirmation.notification ? confirmation.notification : 'FAILED'}" />
                                    </span>
                                </c:otherwise>
                            </c:choose>
                        </span>
                    </div>
                </div>

                <c:if test="${confirmation.invoice != null}">
                    <hr class="summary-divider">
                    <div class="summary-list">
                        <div class="summary-row summary-discount">
                            <span class="label">Insurance Covered</span>
                            <span class="value">
                                <fmt:formatNumber value="${confirmation.invoice.insuranceCovered}" type="number"
                                                  minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP
                            </span>
                        </div>
                        <div class="summary-row">
                            <span class="label">Booking Fee</span>
                            <span class="value">
                                <fmt:formatNumber value="${confirmation.invoice.bookingFee}" type="number"
                                                  minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP
                            </span>
                        </div>
                    </div>

                    <hr class="summary-divider">

                    <div class="summary-total">
                        <span>Total Amount</span>
                        <span class="amount">
                            <fmt:formatNumber value="${confirmation.invoice.total}" type="number"
                                              minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP
                        </span>
                    </div>
                </c:if>

                <div class="actions-inline" style="margin-top: 28px;">
                    <a class="btn btn-primary btn-lg" href="${pageContext.request.contextPath}/my-appointments">View My Appointments</a>
                    <a class="btn btn-secondary btn-lg" href="${pageContext.request.contextPath}/doctors">Browse Doctors</a>
                </div>
            </div>
        </div>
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
