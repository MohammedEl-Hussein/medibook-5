<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" isErrorPage="true" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Error - <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></title>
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
            <c:choose>
                <c:when test="${not empty sessionScope.patient_id}">
                    <a class="btn btn-ghost btn-sm" href="${pageContext.request.contextPath}/doctors">Doctors</a>
                    <a class="btn btn-ghost btn-sm" href="${pageContext.request.contextPath}/my-appointments">My Appointments</a>
                    <a class="btn btn-ghost btn-sm" href="${pageContext.request.contextPath}/doctor">Doctor Dashboard</a>
                    <a class="btn btn-secondary btn-sm" href="${pageContext.request.contextPath}/logout">Logout</a>
                </c:when>
                <c:otherwise>
                    <a class="btn btn-secondary btn-sm" href="${pageContext.request.contextPath}/login.jsp">Login</a>
                </c:otherwise>
            </c:choose>
        </div>
    </div>
</header>

<main class="main-content">
    <div class="container">
        <div class="card card-elevated auth-card error-wrapper">
            <div class="error-icon">!</div>

            <c:set var="resolvedStatus" value="${requestScope.statusCode}" />
            <c:if test="${empty resolvedStatus}">
                <c:set var="resolvedStatus" value="${requestScope['jakarta.servlet.error.status_code']}" />
            </c:if>

            <c:set var="resolvedMessage" value="${requestScope.errorMessage}" />
            <c:if test="${empty resolvedMessage}">
                <c:choose>
                    <c:when test="${resolvedStatus == 404}">
                        <c:set var="resolvedMessage" value="The requested page or resource was not found." />
                    </c:when>
                    <c:when test="${resolvedStatus == 503}">
                        <c:set var="resolvedMessage" value="This service is temporarily unavailable, please try again" />
                    </c:when>
                    <c:otherwise>
                        <c:set var="resolvedMessage" value="Unable to complete your request right now. Please try again." />
                    </c:otherwise>
                </c:choose>
            </c:if>

            <h1 class="page-title" style="font-size: 1.5rem; margin-bottom: 12px;">
                Something Went Wrong
            </h1>

            <c:if test="${not empty resolvedStatus or not empty requestScope.errorCode}">
                <div style="margin-bottom: 16px;">
                    <span class="badge badge-cancelled">
                        <c:if test="${not empty resolvedStatus}">HTTP <c:out value="${resolvedStatus}" /></c:if>
                        <c:if test="${not empty resolvedStatus and not empty requestScope.errorCode}"> &middot; </c:if>
                        <c:if test="${not empty requestScope.errorCode}"><c:out value="${requestScope.errorCode}" /></c:if>
                    </span>
                </div>
            </c:if>

            <p class="error-message-text">
                <c:out value="${resolvedMessage}" />
            </p>

            <div class="actions-inline">
                <c:choose>
                    <c:when test="${not empty requestScope.backUrl}">
                        <a class="btn btn-primary" href="${requestScope.backUrl}">&larr; Go Back</a>
                    </c:when>
                    <c:otherwise>
                        <button type="button" class="btn btn-primary" onclick="history.back()">&larr; Go Back</button>
                    </c:otherwise>
                </c:choose>

                <c:choose>
                    <c:when test="${not empty sessionScope.patient_id}">
                        <a class="btn btn-secondary" href="${pageContext.request.contextPath}/doctors">Browse Doctors</a>
                        <a class="btn btn-ghost" href="${pageContext.request.contextPath}/my-appointments">My Appointments</a>
                    </c:when>
                    <c:otherwise>
                        <a class="btn btn-secondary" href="${pageContext.request.contextPath}/login.jsp">Login</a>
                    </c:otherwise>
                </c:choose>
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
