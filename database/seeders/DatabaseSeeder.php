<?php

namespace Database\Seeders;

use App\Models\Course;
use App\Models\SinhVien;
use App\Models\User;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;

class DatabaseSeeder extends Seeder
{
    public function run(): void
    {
        // Tạo tài khoản đăng nhập cho sinh viên làm bài thi
        $user = User::firstOrCreate(
            ['email' => '0170667@st.huce.edu.vn'],
            [
                'name'     => 'Nguyễn Huy Huấn',
                'password' => Hash::make('0170667'),
            ]
        );

        // Tạo bản ghi sinh viên tương ứng
        SinhVien::firstOrCreate(
            ['student_code' => '0170667'],
            [
                'user_id'   => $user->id,
                'full_name' => 'Nguyễn Huy Huấn',
                'email'     => '0170667@st.huce.edu.vn',
            ]
        );

        // Tạo thêm một số sinh viên mẫu (không có tài khoản login)
        $sinhViensMau = [
            ['student_code' => '0170668', 'full_name' => 'Trần Thị Bình', 'email' => '0170668@st.huce.edu.vn'],
            ['student_code' => '0170669', 'full_name' => 'Lê Văn Cường',  'email' => '0170669@st.huce.edu.vn'],
            ['student_code' => '0170670', 'full_name' => 'Phạm Thị Dung', 'email' => '0170670@st.huce.edu.vn'],
        ];

        foreach ($sinhViensMau as $sv) {
            SinhVien::firstOrCreate(['student_code' => $sv['student_code']], $sv);
        }

        // Tạo học phần mẫu
        $coursesMau = [
            ['course_code' => 'INT101', 'course_name' => 'Lập trình căn bản',        'max_seats' => 40, 'credits' => 3],
            ['course_code' => 'INT201', 'course_name' => 'Cơ sở dữ liệu',            'max_seats' => 35, 'credits' => 3],
            ['course_code' => 'INT301', 'course_name' => 'Lập trình Web',             'max_seats' => 30, 'credits' => 4],
            ['course_code' => 'INT401', 'course_name' => 'Mạng máy tính',             'max_seats' => 25, 'credits' => 3],
            ['course_code' => 'MATH101','course_name' => 'Giải tích 1',               'max_seats' => 50, 'credits' => 4],
            ['course_code' => 'MATH201','course_name' => 'Đại số tuyến tính',         'max_seats' => 50, 'credits' => 3],
            ['course_code' => 'PHY101', 'course_name' => 'Vật lý đại cương',          'max_seats' => 45, 'credits' => 3],
            ['course_code' => 'INT501', 'course_name' => 'Trí tuệ nhân tạo',          'max_seats' => 20, 'credits' => 4],
        ];

        foreach ($coursesMau as $c) {
            Course::firstOrCreate(['course_code' => $c['course_code']], $c);
        }
    }
}
