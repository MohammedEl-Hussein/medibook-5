<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fmt" uri="jakarta.tags.fmt" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<fmt:setLocale value="en_US" />
<c:if test="${requestScope.doctors == null and empty requestScope.errorMessage}">
    <c:redirect url="/doctors" />
</c:if>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Doctors - <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></title>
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
        <section class="hero-banner">
            <div>
                <h2 class="hero-greeting">Hello, <c:out value="${sessionScope.patient_name}" /></h2>
                <p class="hero-sub">Browse our clinic specialists, filter by specialty, and check available appointment slots.</p>
            </div>
        </section>

        <c:if test="${not empty errorMessage}">
            <div class="alert alert-danger">
                <c:out value="${errorMessage}" />
            </div>
        </c:if>

        <div class="card filter-card">
            <form method="get" action="${pageContext.request.contextPath}/doctors" class="inline-filter-form">
                <div class="form-group">
                    <label class="form-label" for="specialty">Filter by Specialty</label>
                    <select class="form-control" id="specialty" name="specialty">
                        <option value="">All Specialties</option>
                        <c:forEach var="spec" items="${specialties}">
                            <option value="${fn:escapeXml(spec)}" ${selectedSpecialty eq spec ? 'selected' : ''}>
                                <c:out value="${spec}" />
                            </option>
                        </c:forEach>
                    </select>
                </div>
                <button type="submit" class="btn btn-primary">Apply Filter</button>
                <c:if test="${not empty selectedSpecialty}">
                    <a class="btn btn-secondary" href="${pageContext.request.contextPath}/doctors">Reset</a>
                </c:if>
            </form>
        </div>

        <c:choose>
            <c:when test="${empty doctors}">
                <div class="card empty-state">
                    <h3>No doctors found</h3>
                    <p>No doctors matched the selected specialty.</p>
                    <a class="btn btn-primary" href="${pageContext.request.contextPath}/doctors">Show All Doctors</a>
                </div>
            </c:when>
            <c:otherwise>
                <div class="doctor-grid">
                    <c:forEach var="doc" items="${doctors}">
                        <article class="doctor-card">
                            <div>
                                <div class="doctor-card-top">
                                    <h3 class="doctor-name"><c:out value="${doc.name}" /></h3>
                                    <span class="badge badge-specialty"><c:out value="${doc.specialty}" /></span>
                                </div>
                                <div class="doctor-meta">
                                    <span class="room-chip">
                                        Room <strong><c:out value="${not empty doc.room ? doc.room : 'TBA'}" /></strong>
                                    </span>
                                </div>
                            </div>

                            <div class="doctor-card-footer">
                                <div>
                                    <span class="doctor-fee-label">Consultation Fee</span>
                                    <span class="doctor-fee">
                                        <fmt:formatNumber value="${doc.consultationFee}" type="number"
                                                          minFractionDigits="2" maxFractionDigits="2" groupingUsed="false" /> EGP
                                    </span>
                                </div>
                                <a class="btn btn-primary"
                                   href="${pageContext.request.contextPath}/slots?doctor_id=${doc.doctorId}">
                                    View Slots &rarr;
                                </a>
                            </div>
                        </article>
                    </c:forEach>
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
