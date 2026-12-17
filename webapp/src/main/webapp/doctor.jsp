<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<c:if test="${requestScope.doctors == null}">
    <c:redirect url="/doctor" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Doctor Dashboard - <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></title>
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
            <a class="btn btn-ghost btn-sm" href="${pageContext.request.contextPath}/my-appointments">My Appointments</a>
            <a class="btn btn-ghost btn-sm nav-active" href="${pageContext.request.contextPath}/doctor">Doctor Dashboard</a>
            <a class="btn btn-secondary btn-sm" href="${pageContext.request.contextPath}/logout">Logout</a>
        </div>
    </div>
</header>

<main class="main-content">
    <div class="container">
        <section class="hero-banner">
            <div>
                <h2 class="hero-greeting">Hello, <c:out value="${sessionScope.patient_name}" /></h2>
                <p class="hero-sub">Doctor Dashboard &mdash; pick a specialist and date to view scheduled visits and mark appointments completed.</p>
            </div>
        </section>

        <c:if test="${param.completed == '1'}">
            <div class="alert alert-success">
                Appointment marked as <strong>COMPLETED</strong>. The patient's completed visits count was incremented.
            </div>
        </c:if>

        <div class="card filter-card">
            <form method="get" action="${pageContext.request.contextPath}/doctor" class="inline-filter-form">
                <div class="form-group" style="flex: 1; min-width: 240px;">
                    <label class="form-label" for="doctor_id">Doctor</label>
                    <select class="form-control" id="doctor_id" name="doctor_id" required>
                        <option value="">-- Choose a doctor --</option>
                        <c:forEach var="doc" items="${doctors}">
                            <option value="${doc.doctorId}" ${selectedDoctorId == doc.doctorId ? 'selected' : ''}>
                                <c:out value="${doc.name}" /> (<c:out value="${doc.specialty}" /> - Room <c:out value="${doc.room}" />)
                            </option>
                        </c:forEach>
                    </select>
                </div>

                <div class="form-group" style="min-width: 190px;">
                    <label class="form-label" for="date">Date</label>
                    <input class="form-control" type="date" id="date" name="date"
                           value="${fn:escapeXml(not empty selectedDate ? selectedDate : '2026-12-27')}" required>
                </div>

                <button type="submit" class="btn btn-primary">Load Appointments</button>
            </form>
        </div>

        <c:choose>
            <c:when test="${not searchExecuted}">
                <div class="card empty-state">
                    <h3>Select a doctor and date</h3>
                    <p>Choose a specialist and date above to view that day's appointments.</p>
                </div>
            </c:when>
            <c:when test="${empty appointments}">
                <div class="card empty-state">
                    <h3>No appointments on <c:out value="${selectedDate}" /></h3>
                    <p>
                        <c:out value="${selectedDoctor != null ? selectedDoctor.name : 'Selected doctor'}" />
                        has no scheduled appointments for this date.
                    </p>
                </div>
            </c:when>
            <c:otherwise>
                <div class="card table-card">
                    <div class="table-header-bar">
                        <div>
                            <strong><c:out value="${selectedDoctor != null ? selectedDoctor.name : ''}" /></strong>
                            <span class="cell-secondary">
                                &middot; <c:out value="${selectedDate}" />
                                <c:if test="${selectedDoctor != null and not empty selectedDoctor.room}">
                                    &middot; Room <c:out value="${selectedDoctor.room}" />
                                </c:if>
                            </span>
                        </div>
                        <span class="badge badge-neutral">${fn:length(appointments)} appointment(s)</span>
                    </div>

                    <div class="table-wrap">
                        <table class="data-table">
                            <thead>
                                <tr>
                                    <th>#</th>
                                    <th>Time</th>
                                    <th>Patient</th>
                                    <th>Reason</th>
                                    <th>Status</th>
                                    <th>Action</th>
                                </tr>
                            </thead>
                            <tbody>
                                <c:forEach var="appt" items="${appointments}">
                                    <tr>
                                        <td><strong>#<c:out value="${appt.appointmentId}" /></strong></td>
                                        <td><strong><c:out value="${not empty appt.startTime ? appt.startTime : '-'}" /></strong></td>
                                        <td>
                                            <div class="cell-primary">
                                                <c:choose>
                                                    <c:when test="${not empty appt.patientName}">
                                                        <c:out value="${appt.patientName}" />
                                                    </c:when>
                                                    <c:otherwise>
                                                        Patient #<c:out value="${appt.patientId}" />
                                                    </c:otherwise>
                                                </c:choose>
                                            </div>
                                            <div class="cell-secondary">Patient ID #<c:out value="${appt.patientId}" /></div>
                                        </td>
                                        <td class="reason-cell"><c:out value="${not empty appt.reason ? appt.reason : '-'}" /></td>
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
                                                    <form class="inline-form" method="post" action="${pageContext.request.contextPath}/doctor"
                                                          onsubmit="return confirm('Mark appointment #${appt.appointmentId} as COMPLETED?');">
                                                        <input type="hidden" name="appointment_id" value="${appt.appointmentId}">
                                                        <input type="hidden" name="doctor_id" value="${selectedDoctorId}">
                                                        <input type="hidden" name="date" value="${fn:escapeXml(selectedDate)}">
                                                        <button type="submit" class="btn btn-primary btn-sm">Mark Completed</button>
                                                    </form>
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
