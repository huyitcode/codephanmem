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

        // Nạp danh mục 32 học phần chuẩn từ research/catalog_v1.json để đồng bộ 100% giữa Laravel và AI Service
        $catalogPath = base_path('research/catalog_v1.json');
        $catalog = json_decode(file_get_contents($catalogPath), true);
        $catalogVersion = $catalog['catalog_version'] ?? config('registration.catalog_version', 'catalog_v1');

        foreach ($catalog['courses'] ?? [] as $c) {
            $course = Course::firstOrCreate(
                ['course_code' => $c['course_code']],
                [
                    'course_name' => $c['course_name'],
                    'max_seats'   => $c['max_seats'] ?? 35,
                    'credits'     => $c['credits'] ?? 3,
                ]
            );

            $aliases = array_merge([[$c['course_name'], 'full_name']], array_map(fn($a) => [$a, 'abbreviation'], $c['aliases'] ?? []));
            foreach ($aliases as [$alias, $type]) {
                $normalized = mb_strtolower(trim($alias), 'UTF-8');
                CourseAlias::firstOrCreate(
                    [
                        'course_id'        => $course->id,
                        'normalized_alias' => $normalized,
                        'catalog_version'  => $catalogVersion,
                    ],
                    [
                        'alias'      => $alias,
                        'alias_type' => $type,
                    ]
                );
            }
        }
    }
}
