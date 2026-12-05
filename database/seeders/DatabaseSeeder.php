<?php

namespace Database\Seeders;

use App\Models\Course;
use App\Models\CourseAlias;
use App\Models\SinhVien;
use App\Models\User;
use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\Hash;

class DatabaseSeeder extends Seeder
{
    public function run(): void
    {
        // Tạo tài khoản đăng nhập mẫu phục vụ demo
        $user = User::firstOrCreate(
            ['email' => 'sinhvien@example.com'],
            [
                'name'     => 'Sinh Viên Demo',
                'password' => Hash::make('12345678'),
            ]
        );

        // Tạo bản ghi sinh viên tương ứng
        SinhVien::firstOrCreate(
            ['student_code' => 'SV202667'],
            [
                'user_id'   => $user->id,
                'full_name' => 'Sinh Viên Demo',
                'email'     => 'sinhvien@example.com',
            ]
        );

        // Tạo thêm một số sinh viên mẫu (không có tài khoản login)
        $sinhViensMau = [
            ['student_code' => 'SV202668', 'full_name' => 'Trần Thị Bình', 'email' => 'sv202668@example.com'],
            ['student_code' => 'SV202669', 'full_name' => 'Lê Văn Cường',  'email' => 'sv202669@example.com'],
            ['student_code' => 'SV202670', 'full_name' => 'Phạm Thị Dung', 'email' => 'sv202670@example.com'],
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

        // Tạo từ điển bí danh mẫu phục vụ trợ lý và đối chứng
        $aliasesMap = [
            'INT101' => [['Lập trình căn bản', 'full_name'], ['ltcb', 'abbreviation']],
            'INT201' => [['Cơ sở dữ liệu', 'full_name'], ['csdl', 'abbreviation']],
            'INT301' => [['Lập trình Web', 'full_name'], ['lt web', 'abbreviation']],
            'INT401' => [['Mạng máy tính', 'full_name'], ['mmt', 'abbreviation']],
            'MATH101' => [['Giải tích 1', 'full_name'], ['gt1', 'abbreviation']],
            'MATH201' => [['Đại số tuyến tính', 'full_name'], ['dstt', 'abbreviation']],
            'PHY101' => [['Vật lý đại cương', 'full_name'], ['vldc', 'abbreviation']],
            'INT501' => [['Trí tuệ nhân tạo', 'full_name'], ['ttnt', 'abbreviation']],
        ];

        $catalogVersion = config('registration.catalog_version', 'catalog_v1');
        foreach ($aliasesMap as $code => $items) {
            $course = Course::where('course_code', $code)->first();
            if (!$course) {
                continue;
            }
            foreach ($items as [$alias, $type]) {
                $normalized = mb_strtolower(trim($alias), 'UTF-8');
                CourseAlias::firstOrCreate(
                    [
                        'course_id' => $course->id,
                        'normalized_alias' => $normalized,
                        'catalog_version' => $catalogVersion,
                    ],
                    [
                        'alias' => $alias,
                        'alias_type' => $type,
                    ]
                );
            }
        }
    }
}
