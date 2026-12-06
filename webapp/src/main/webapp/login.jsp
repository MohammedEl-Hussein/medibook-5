<%@ page contentType="text/html; charset=UTF-8" pageEncoding="UTF-8" %>
<%@ taglib prefix="c" uri="jakarta.tags.core" %>
<%@ taglib prefix="fn" uri="jakarta.tags.functions" %>
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login - <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /></title>
    <link rel="stylesheet" href="${pageContext.request.contextPath}/css/styles.css">
</head>
<body>
<header class="navbar">
    <div class="container navbar-inner">
        <a class="brand" href="${pageContext.request.contextPath}/login.jsp">
            <span class="brand-mark">+</span>
            <span class="brand-text">
                <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" />
                <span class="brand-sub">Clinic Appointment System</span>
            </span>
        </a>
        <div class="nav-actions">
            <a class="btn btn-secondary btn-sm" href="${pageContext.request.contextPath}/register.jsp">Register</a>
        </div>
    </div>
</header>

<main class="main-content">
    <div class="container">
        <div class="auth-wrapper">
            <div class="auth-header">
                <div class="auth-icon">+</div>
                <h1>Welcome Back</h1>
                <p>Sign in to <c:out value="${not empty clinicName ? clinicName : 'MediBook-5'}" /> to browse doctors and slots.</p>
            </div>

            <c:if test="${param.registered == '1'}">
                <div class="alert alert-success">
                    Account created successfully. Please log in.
                </div>
            </c:if>

            <c:if test="${param.loggedOut == '1'}">
                <div class="alert alert-info">
                    You have been logged out.
                </div>
            </c:if>

            <c:if test="${not empty errorMessage}">
                <div class="alert alert-danger">
                    <c:out value="${errorMessage}" />
                </div>
            </c:if>

            <div class="card card-elevated auth-card">
                <form method="post" action="${pageContext.request.contextPath}/login">
                    <div class="form-group">
                        <label class="form-label" for="email">Email</label>
                        <input class="form-control" type="email" id="email" name="email"
                               value="${fn:escapeXml(formEmail)}" placeholder="you@example.com" required autofocus>
                    </div>

                    <div class="form-group">
                        <label class="form-label" for="password">Password</label>
                        <input class="form-control" type="password" id="password" name="password"
                               placeholder="Enter your password" required>
                    </div>

                    <button type="submit" class="btn btn-primary btn-lg btn-block">Login</button>
                </form>
            </div>

            <p class="auth-footer">
                New patient?
                <a href="${pageContext.request.contextPath}/register.jsp">Create an account</a>
            </p>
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
