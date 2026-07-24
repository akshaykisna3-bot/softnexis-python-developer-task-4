# Asynchronous API Wrapper Library (GitHub API)

**Domain:** Python Developer  
**Internship Program:** SoftNexis Internship  

---

## 📌 Project Overview
An asynchronous, object-oriented Python client library for the GitHub REST API built using `aiohttp` and `asyncio`. It provides async connection pooling, pagination streaming, rate limit detection, and custom exception handling.

---

## 🛠️ Features
- **Async Connection Pooling:** Reuses HTTP sessions with `aiohttp.ClientSession` for non-blocking execution.
- **Async Generators for Pagination:** Streams paginated resources using `async for`.
- **Custom Error Handling:** Maps HTTP status codes to typed exceptions (`NotFoundError`, `RateLimitError`).
- **Rate Limit Monitoring:** Reads `X-RateLimit-Remaining` headers to manage usage limits.

---

## 🚀 How to Run

1. **Install Dependencies:**
   ```bash
   pip install aiohttp
