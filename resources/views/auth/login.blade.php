<!DOCTYPE html>
<html lang="vi">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Đăng Nhập - HuanNH_0170667</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/css/bootstrap.min.css" rel="stylesheet">
    <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.3/font/bootstrap-icons.min.css" rel="stylesheet">
    <style>
        body {
            min-height: 100vh;
            background: linear-gradient(135deg, #1a3c5e 0%, #2d7dd2 100%);
            display: flex;
            align-items: center;
            justify-content: center;
        }
        .login-card {
            width: 100%;
            max-width: 420px;
            border-radius: 16px;
            border: none;
            box-shadow: 0 8px 32px rgba(0,0,0,.25);
        }
        .login-header {
            background: #1a3c5e;
            color: #fff;
            border-radius: 16px 16px 0 0;
            padding: 2rem;
            text-align: center;
        }
        .login-header .icon { font-size: 3rem; }
        .btn-login {
            background: #1a3c5e;
            border: none;
            font-weight: 600;
            letter-spacing: .5px;
        }
        .btn-login:hover { background: #15304d; }
        .form-control:focus { border-color: #2d7dd2; box-shadow: 0 0 0 .2rem rgba(45,125,210,.2); }
        footer { color: rgba(255,255,255,.5); font-size: .82rem; margin-top: 1.5rem; text-align: center; }
    </style>
</head>
<body>
    <div class="w-100 px-3">
        <div class="card login-card mx-auto">
            <div class="login-header">
                <div class="icon"><i class="bi bi-mortarboard-fill"></i></div>
                <h4 class="mt-2 mb-0 fw-bold">Hệ Thống Đăng Ký Học Phần</h4>
                <p class="mb-0 mt-1 opacity-75 small">Trường Đại học Xây dựng Hà Nội</p>
            </div>
            <div class="card-body p-4">
                <h5 class="text-center mb-4 text-secondary">Đăng nhập tài khoản sinh viên</h5>

                @if($errors->any())
                    <div class="alert alert-danger py-2">
                        <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ $errors->first() }}
                    </div>
                @endif

                <form method="POST" action="{{ route('login.post') }}">
                    @csrf
                    <div class="mb-3">
                        <label class="form-label fw-semibold">
                            <i class="bi bi-envelope me-1"></i>Email sinh viên
                        </label>
                        <input type="email" name="email" class="form-control @error('email') is-invalid @enderror"
                               placeholder="mssv@st.huce.edu.vn"
                               value="{{ old('email', '0170667@st.huce.edu.vn') }}" autofocus required>
                        @error('email')
                            <div class="invalid-feedback">{{ $message }}</div>
                        @enderror
                    </div>

                    <div class="mb-4">
                        <label class="form-label fw-semibold">
                            <i class="bi bi-lock me-1"></i>Mật khẩu (MSSV)
                        </label>
                        <input type="password" name="password" class="form-control"
                               placeholder="Nhập MSSV của bạn"
                               value="0170667" required>
                    </div>

                    <div class="d-flex justify-content-between align-items-center mb-4">
                        <div class="form-check">
                            <input class="form-check-input" type="checkbox" name="remember" id="remember">
                            <label class="form-check-label text-secondary" for="remember">Ghi nhớ đăng nhập</label>
                        </div>
                    </div>

                    <button type="submit" class="btn btn-login btn-primary w-100 py-2">
                        <i class="bi bi-box-arrow-in-right me-2"></i>Đăng nhập
                    </button>
                </form>

                <div class="mt-3 p-3 bg-light rounded text-secondary small">
                    <i class="bi bi-info-circle me-1"></i>
                    <strong>Gợi ý:</strong> Email: <code>0170667@st.huce.edu.vn</code> &mdash; Mật khẩu: <code>0170667</code>
                </div>
            </div>
        </div>
        <footer>HuanNH &mdash; MSSV: 0170667</footer>
    </div>
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.3/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
