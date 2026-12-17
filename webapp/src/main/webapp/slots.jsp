<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<fmt:setLocale value="en_US" />
<c:if test="${requestScope.doctor == null and empty requestScope.errorMessage}">
    <c:redirect url="/doctors" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Available Slots - <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></title>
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
                <span><c:out value="${doctor.name}" /></span>
            </c:if>
        </div>

        <h2 class="page-greeting">Hello, <c:out value="${sessionScope.patient_name}" /></h2>

        <c:if test="${not empty errorMessage}">
            <div class="alert alert-danger">
                <c:out value="${errorMessage}" />
            </div>
        </c:if>

        <c:if test="${doctor != null}">
            <div class="page-header">
                <div>
                    <h1 class="page-title"><c:out value="${doctor.name}" /></h1>
                    <p class="page-subtitle">
                        <span class="badge badge-specialty"><c:out value="${doctor.specialty}" /></span>
                        &nbsp;&middot;&nbsp; Room <strong><c:out value="${doctor.room}" /></strong>
                        &nbsp;&middot;&nbsp; Consultation Fee:
                        <strong><fmt:formatNumber value="${doctor.consultationFee}" type="number"
                                                  minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP</strong>
                    </p>
                </div>
                <a class="btn btn-secondary" href="${pageContext.request.contextPath}/doctors">&larr; Back to Doctors</a>
            </div>

            <div class="card filter-card">
                <form method="get" action="${pageContext.request.contextPath}/slots" class="inline-filter-form">
                    <input type="hidden" name="doctor_id" value="${doctor.doctorId}">
                    <div class="form-group">
                        <label class="form-label" for="date">Filter by Date</label>
                        <input class="form-control" type="date" id="date" name="date" value="${fn:escapeXml(selectedDate)}">
                    </div>
                    <button type="submit" class="btn btn-primary">Filter Slots</button>
                    <c:if test="${not empty selectedDate}">
                        <a class="btn btn-secondary" href="${pageContext.request.contextPath}/slots?doctor_id=${doctor.doctorId}">Show All Dates</a>
                    </c:if>
                </form>
            </div>

            <c:choose>
                <c:when test="${empty slotsByDate}">
                    <div class="card empty-state">
                        <h3>No available slots</h3>
                        <p>
                            <c:choose>
                                <c:when test="${not empty selectedDate}">
                                    No available slots for <c:out value="${doctor.name}" /> on <c:out value="${selectedDate}" />.
                                </c:when>
                                <c:otherwise>
                                    No available slots found for <c:out value="${doctor.name}" />.
                                </c:otherwise>
                            </c:choose>
                        </p>
                        <a class="btn btn-primary" href="${pageContext.request.contextPath}/doctors">Back to Doctors</a>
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
                                    <a class="slot-tile slot-tile-link"
                                       href="${pageContext.request.contextPath}/quote?doctor_id=${doctor.doctorId}&amp;slot_id=${slot.slotId}">
                                        <span class="slot-time"><c:out value="${slot.startTime}" /></span>
                                        <span class="badge badge-available">
                                            <c:out value="${not empty slot.status ? slot.status : 'AVAILABLE'}" />
                                        </span>
                                        <span class="slot-action">Select &amp; Quote &rarr;</span>
                                    </a>
                                </c:forEach>
                            </div>
                        </section>
                    </c:forEach>
                </c:otherwise>
            </c:choose>
        </c:if>

        <c:if test="${doctor == null}">
            <a class="btn btn-primary" href="${pageContext.request.contextPath}/doctors">Back to Doctors</a>
        </c:if>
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
