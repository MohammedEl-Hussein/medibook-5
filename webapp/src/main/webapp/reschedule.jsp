<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:if test="${requestScope.appointment == null or requestScope.doctor == null}">
    <c:redirect url="/my-appointments" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reschedule Appointment #${appointment.appointmentId} - <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></title>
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
        <div class="breadcrumb">
            <a href="${pageContext.request.contextPath}/my-appointments">My Appointments</a>
            <span>/</span>
            <span>Reschedule #<c:out value="${appointment.appointmentId}" /></span>
        </div>

        <h2 class="page-greeting">Hello, <c:out value="${sessionScope.patient_name}" /></h2>

        <div class="page-header">
            <div>
                <h1 class="page-title">Reschedule Appointment #<c:out value="${appointment.appointmentId}" /></h1>
                <p class="page-subtitle">
                    Choose a new available slot with <strong><c:out value="${doctor.name}" /></strong>
                    (<span class="badge badge-specialty"><c:out value="${doctor.specialty}" /></span> &middot; Room <c:out value="${doctor.room}" />).
                    Your invoice stays the same.
                </p>
            </div>
            <a class="btn btn-secondary" href="${pageContext.request.contextPath}/my-appointments">&larr; Back to My Appointments</a>
        </div>

        <div class="alert alert-info">
            <strong>Current Slot:</strong>
            <c:choose>
                <c:when test="${not empty appointment.slotDate}">
                    <c:out value="${appointment.slotDate}" /> at <c:out value="${appointment.startTime}" />
                </c:when>
                <c:otherwise>
                    Slot #<c:out value="${appointment.slotId}" />
                </c:otherwise>
            </c:choose>
        </div>

        <c:choose>
            <c:when test="${empty slotsByDate}">
                <div class="card empty-state">
                    <h3>No alternative slots available</h3>
                    <p>There are currently no other open time slots for <c:out value="${doctor.name}" />.</p>
                    <a class="btn btn-primary" href="${pageContext.request.contextPath}/my-appointments">Return to My Appointments</a>
                </div>
            </c:when>
            <c:otherwise>
                <c:forEach var="entry" items="${slotsByDate}">
                    <section class="card date-group">
                        <div class="date-group-header">
                            <h3 class="date-group-title"><c:out value="${entry.key}" /></h3>
                            <span class="badge badge-neutral">${fn:length(entry.value)} available</span>
                        </div>
                        <div class="slot-grid">
                            <c:forEach var="slot" items="${entry.value}">
                                <form method="post" action="${pageContext.request.contextPath}/reschedule" style="margin: 0;"
                                      onsubmit="return confirm('Move appointment #${appointment.appointmentId} to ${slot.slotDate} at ${slot.startTime}?');">
                                    <input type="hidden" name="appointment_id" value="${appointment.appointmentId}">
                                    <input type="hidden" name="new_slot_id" value="${slot.slotId}">
                                    <button type="submit" class="slot-tile slot-tile-btn">
                                        <span class="slot-time"><c:out value="${slot.startTime}" /></span>
                                        <span class="badge badge-available">AVAILABLE</span>
                                        <span class="slot-action">Move Here &rarr;</span>
                                    </button>
                                </form>
                            </c:forEach>
                        </div>
                    </section>
                </c:forEach>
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
