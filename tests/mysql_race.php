<?php
// CLI only. The Python runner provisions a disposable database for these workers.
use App\Http\Controllers\AssistantController;
use App\Models\{User, SinhVien, Course, AssistantActionRequest, Enrollment};
use Illuminate\Support\Facades\{Auth, DB, Artisan};

require __DIR__.'/../vendor/autoload.php';
$app = require __DIR__.'/../bootstrap/app.php';
$app->make(Illuminate\Contracts\Console\Kernel::class)->bootstrap();
if (!app()->environment('testing') || config('database.connections.mysql.database') !== 'study_race'
    || config('database.default') !== 'mysql' || !getenv('STUDY_RACE_PORT')) {
    throw new RuntimeException('Use the isolated runner.');
}
config(['database.connections.mysql.url'=>null, 'database.connections.mysql.host'=>'127.0.0.1',
    'database.connections.mysql.port'=>getenv('STUDY_RACE_PORT'), 'database.connections.mysql.unix_socket'=>'',
    'registration.window.start_hour'=>0, 'registration.window.end_hour'=>24]);
if ($argv[1] === 'migrate') {
    if (Artisan::call('migrate', ['--force'=>true])) throw new RuntimeException(Artisan::output());
    echo json_encode(DB::selectOne('SELECT VERSION() AS version, @@transaction_isolation AS isolation_level')).PHP_EOL;
    foreach ([1,2] as $i) {
        $user = User::create(['name'=>"Test $i",'email'=>"$i@example.com",'password'=>'dummy']);
        SinhVien::create(['user_id'=>$user->id,'student_code'=>"SV0$i",'full_name'=>"Test $i",'email'=>$user->email]);
    }
    exit;
}
$controller = app(AssistantController::class);
while ($input = fgets(STDIN)) {
    [$op, $n] = json_decode($input, true);
    $scenario = $n < 50 ? 'seat' : ['repeat','cancel','credits'][$n-50];
    if ($op === 'prepare') {
        $actions = [];
        $courses = [];
        foreach ([1,2] as $i) {
            $student = $scenario === 'seat' ? $i : 1;
            $code = "C$n-".($scenario === 'credits' ? $i : 1);
            $c = Course::firstOrCreate(['course_code'=>$code], ['course_name'=>$code,'credits'=>$scenario === 'credits'? 9:1,'max_seats'=>1]);
            $courses[] = $c->id;
            $actions[] = AssistantActionRequest::create(['user_id'=>$student,'student_id'=>$student,
                'course_ids'=>[$c->id],'course_codes'=>[$code],'payload_hash'=>hash('sha256',$code),
                'status'=>'preview_ready','expires_at'=>now()->addMinutes(5)])->id;
        }
        echo json_encode($actions).PHP_EOL;
    } elseif ($op === 'check') {
        $count = Enrollment::count();
        $states = AssistantActionRequest::pluck('status')->all();
        // Each run owns its own newly created test fixtures.
        Enrollment::whereIn('course_id', $courses)->delete();
        AssistantActionRequest::whereIn('id', $actions)->delete();
        echo json_encode([$count,$states]).PHP_EOL;
    } else {
        Auth::setUser(User::findOrFail($argv[1] === 'second' && $scenario === 'seat' ? 2 : 1));
        echo "ready\n";
        fgets(STDIN);
        $result = $scenario === 'cancel' && $argv[1] === 'second' ? $controller->cancel($op) : $controller->confirm($op);
        echo json_encode([$result->status(),$result->getData(true)]).PHP_EOL;
    }
}
