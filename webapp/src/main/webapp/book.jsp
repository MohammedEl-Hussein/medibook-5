<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<fmt:setLocale value="en_US" />
<c:if test="${requestScope.quote == null and empty requestScope.errorMessage}">
    <c:redirect url="/doctors" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Book Appointment - <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></title>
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
            <a class="btn btn-ghost btn-sm nav-active" href="${pageContext.request.contextPath}/doctors">Doctors</a>
            <a class="btn btn-ghost btn-sm" href="${pageContext.request.contextPath}/my-appointments">My Appointments</a>
            <a class="btn btn-ghost btn-sm" href="${pageContext.request.contextPath}/doctor">Doctor Dashboard</a>
            <a class="btn btn-secondary btn-sm" href="${pageContext.request.contextPath}/logout">Logout</a>
        </div>
    </div>
</header>

<main class="main-content">
    <div class="container">
        <div class="breadcrumb">
            <a href="${pageContext.request.contextPath}/doctors">Doctors</a>
            <c:if test="${doctor != null}">
                <span>/</span>
                <a href="${pageContext.request.contextPath}/slots?doctor_id=${doctor.doctorId}"><c:out value="${doctor.name}" /></a>
            </c:if>
            <span>/</span>
            <span>Book Appointment</span>
        </div>

        <h2 class="page-greeting">Hello, <c:out value="${sessionScope.patient_name}" /></h2>

        <c:if test="${not empty errorMessage}">
            <div class="alert alert-danger">
                <c:out value="${errorMessage}" />
            </div>
        </c:if>

        <c:choose>
            <c:when test="${doctor != null and slot != null and quote != null}">
                <div class="page-header">
                    <div>
                        <h1 class="page-title">Booking Summary &amp; Price Quote</h1>
                        <p class="page-subtitle">Review your doctor, selected slot, and price breakdown before confirming.</p>
                    </div>
                    <a class="btn btn-secondary" href="${pageContext.request.contextPath}/slots?doctor_id=${doctor.doctorId}">&larr; Change Slot</a>
                </div>

                <div class="two-col">

                    <div class="card card-elevated">
                        <h3 class="card-section-title">Booking Summary</h3>

                        <div class="summary-list">
                            <div class="summary-row">
                                <span class="label">Doctor</span>
                                <span class="value"><c:out value="${doctor.name}" /></span>
                            </div>
                            <div class="summary-row">
                                <span class="label">Specialty</span>
                                <span class="value"><span class="badge badge-specialty"><c:out value="${doctor.specialty}" /></span></span>
                            </div>
                            <div class="summary-row">
                                <span class="label">Room</span>
                                <span class="value"><c:out value="${not empty doctor.room ? doctor.room : 'TBA'}" /></span>
                            </div>
                            <div class="summary-row">
                                <span class="label">Date</span>
                                <span class="value"><c:out value="${slot.slotDate}" /></span>
                            </div>
                            <div class="summary-row">
                                <span class="label">Time</span>
                                <span class="value"><c:out value="${slot.startTime}" /></span>
                            </div>
                        </div>

                        <hr class="summary-divider">

                        <form method="post" action="${pageContext.request.contextPath}/book">
                            <input type="hidden" name="doctor_id" value="${doctor.doctorId}">
                            <input type="hidden" name="slot_id" value="${slot.slotId}">

                            <div class="form-group">
                                <label class="form-label" for="reason">Reason for Visit</label>
                                <textarea class="form-control" id="reason" name="reason" rows="3" maxlength="255"
                                          placeholder="Describe your symptoms or reason for this visit" required>${fn:escapeXml(formReason)}</textarea>
                                <p class="form-hint">Required (up to 255 characters).</p>
                            </div>

                            <button type="submit" class="btn btn-primary btn-lg btn-block">
                                Confirm Booking
                            </button>
                        </form>
                    </div>

                    <div class="card">
                        <h3 class="card-section-title">Price Breakdown</h3>
                        <p class="card-section-sub">Calculated live by the Billing Service before booking.</p>

                        <div class="summary-list">
                            <div class="summary-row">
                                <span class="label">Consultation Fee</span>
                                <span class="value">
                                    <fmt:formatNumber value="${quote.consultationFee}" type="number"
                                                      minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP
                                </span>
                            </div>

                            <div class="summary-row ${quote.loyaltyDiscount > 0 ? 'summary-discount' : ''}">
                                <span class="label">Loyalty Discount (10%)</span>
                                <span class="value">
                                    <c:if test="${quote.loyaltyDiscount > 0}">&minus; </c:if>
                                    <fmt:formatNumber value="${quote.loyaltyDiscount}" type="number"
                                                      minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP
                                </span>
                            </div>

                            <div class="summary-row ${quote.insuranceCovered > 0 ? 'summary-discount' : ''}">
                                <span class="label">
                                    Insurance Coverage
                                    <c:choose>
                                        <c:when test="${not empty quote.insurancePlan}">
                                            (<span class="badge badge-neutral"><c:out value="${quote.insurancePlan}" /></span>)
                                        </c:when>
                                        <c:otherwise>
                                            (None)
                                        </c:otherwise>
                                    </c:choose>
                                </span>
                                <span class="value">
                                    <c:if test="${quote.insuranceCovered > 0}">&minus; </c:if>
                                    <fmt:formatNumber value="${quote.insuranceCovered}" type="number"
                                                      minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP
                                </span>
                            </div>

                            <div class="summary-row">
                                <span class="label">Booking Fee <small class="muted-note">(not insured)</small></span>
                                <span class="value">
                                    + <fmt:formatNumber value="${quote.bookingFee}" type="number"
                                                        minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP
                                </span>
                            </div>
                        </div>

                        <hr class="summary-divider">

                        <div class="summary-total">
                            <span>Total to Pay</span>
                            <span class="amount">
                                <fmt:formatNumber value="${quote.total}" type="number"
                                                  minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP
                            </span>
                        </div>
                    </div>
                </div>
            </c:when>
            <c:otherwise>
                <div class="card empty-state">
                    <h3>Unable to load booking summary</h3>
                    <p>Please go back and pick an available time slot.</p>
                    <div class="actions-inline">
                        <c:if test="${doctor != null}">
                            <a class="btn btn-primary" href="${pageContext.request.contextPath}/slots?doctor_id=${doctor.doctorId}">Back to Slots</a>
                        </c:if>
                        <a class="btn btn-secondary" href="${pageContext.request.contextPath}/doctors">Browse Doctors</a>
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
