<?php

declare(strict_types=1);
namespace App\Providers;
use Illuminate\Support\ServiceProvider;
use Illuminate\Support\Facades\Route;
use App\Http\Controllers\FullPortalPreviewController;
use App\Homologation\PreviewProfiles;
use Illuminate\Support\Facades\RateLimiter;
use Illuminate\Cache\RateLimiting\Limit;
use Illuminate\Http\Request;

/** Registered only by the dedicated isolated synthetic preview entry point. */
final class FullPortalPreviewServiceProvider extends ServiceProvider
{
    public function register(): void { $this->app->singleton(PreviewProfiles::class); }
    public function boot(): void
    {
        RateLimiter::for('preview-register',static fn(Request $request)=>Limit::perMinute(6)->by($request->ip()));
        RateLimiter::for('preview-sandbox',static fn(Request $request)=>Limit::perMinute(6)->by($request->ip()));
        RateLimiter::for('preview-login',static fn(Request $request)=>[Limit::perMinute(60)->by('ip:'.$request->ip()),Limit::perMinute(6)->by('account:'.$request->ip().':'.hash('sha256',(string)$request->input('username','')))]);
        Route::prefix('_preview/portal')->middleware('web')->group(function(): void {
            Route::get('/',[FullPortalPreviewController::class,'login']);
            Route::post('login',[FullPortalPreviewController::class,'authenticate'])->middleware('throttle:preview-login');
            Route::post('logout',[FullPortalPreviewController::class,'logout']);
            Route::get('register',[\App\Http\Controllers\CustomerPreviewController::class,'registerForm']);
            Route::post('register',[\App\Http\Controllers\CustomerPreviewController::class,'register'])->middleware('throttle:preview-register');
            Route::get('shop',[\App\Http\Controllers\CustomerPreviewController::class,'shop']);
            Route::post('shop/orders',[\App\Http\Controllers\CustomerPreviewController::class,'create']);
            Route::get('shop/orders/{id}',[\App\Http\Controllers\CustomerPreviewController::class,'show']);
            // CI-only: authenticated read from the real disposable purchase DB.
            // No account mandate or purchase grant is derived from this snapshot.
            if (getenv('GITHUB_ACTIONS') === 'true'
                && getenv('PORTAL_PREVIEW_LOOPBACK_TEST') === '1') {
                Route::get('shop/orders/{id}/performance-snapshot',
                    [\App\Http\Controllers\PerformanceOrderSnapshotLabController::class,'show']);
                Route::get('shop/orders/{id}/channel-plans',
                    [\App\Http\Controllers\PerformanceChannelPlanLabController::class,'show'])
                    ->name('portal.preview.f423.channel-plans');
                Route::get('shop/orders/{id}/channel-drafts',
                    [\App\Http\Controllers\PerformanceChannelDraftLabController::class,'show'])
                    ->name('portal.preview.f423.channel-drafts');
                Route::post('shop/orders/{id}/channel-plans/{provider}/approve',
                    [\App\Http\Controllers\PerformanceChannelPlanLabController::class,'approve'])
                    ->where('provider','google_ads|meta_ads')
                    ->name('portal.preview.f423.channel-plan-approve');
                // Exact buyer-visible PAUSED mock receipt, no delivery or Ads rights.
                Route::get('shop/orders/{id}/paused-stage-receipt',
                    [\App\Http\Controllers\PerformanceOrderSnapshotLabController::class,'pausedStageReceipt']);
                // CI-only buyer receipt of mock exercise; never provider activation.
                Route::get('shop/orders/{id}/mock-activation-receipt',
                    [\App\Http\Controllers\PerformanceOrderSnapshotLabController::class,'mockActivationReceipt']);
                Route::post('shop/orders/{id}/briefing-review',
                    [\App\Http\Controllers\PerformanceOrderSnapshotLabController::class,'approve']);
                Route::get('shop/orders/{id}/plan-review',
                    [\App\Http\Controllers\PerformanceOrderSnapshotLabController::class,'planReviewForm']);
                Route::post('shop/orders/{id}/plan-review',
                    [\App\Http\Controllers\PerformanceOrderSnapshotLabController::class,'approvePlan']);
                Route::get('shop/orders/{id}/improvement-review',
                    [\App\Http\Controllers\PerformanceOrderSnapshotLabController::class,'improvementReviewForm']);
                Route::post('shop/orders/{id}/improvement-review',
                    [\App\Http\Controllers\PerformanceOrderSnapshotLabController::class,'approveImprovement']);
            }
            Route::post('shop/orders/{id}/payment',[\App\Http\Controllers\CustomerPreviewController::class,'payment']);
            Route::post('shop/orders/{id}/future-billing',[\App\Http\Controllers\CustomerPreviewController::class,'future'])->middleware('throttle:preview-sandbox');
            Route::post('shop/orders/{id}/sandbox',[\App\Http\Controllers\CustomerPreviewController::class,'sandbox'])->middleware('throttle:preview-sandbox');
            Route::post('shop/orders/{id}/briefing',[\App\Http\Controllers\CustomerPreviewController::class,'briefing']);
            Route::post('work/{id}/performance-report',[\App\Http\Controllers\CustomerWorkPreviewController::class,'performanceSubmit'])->middleware('throttle:preview-sandbox');
            Route::post('work/{id}/performance-response',[\App\Http\Controllers\CustomerWorkPreviewController::class,'performanceRespond'])->middleware('throttle:preview-sandbox');
            Route::get('work/{id}',[\App\Http\Controllers\CustomerWorkPreviewController::class,'show']);
            Route::post('work/{id}',[\App\Http\Controllers\CustomerWorkPreviewController::class,'action']);
            Route::get('logo',[FullPortalPreviewController::class,'logo']);
            Route::get('client/{section}',[FullPortalPreviewController::class,'client']);
            Route::get('admin/{section}',[FullPortalPreviewController::class,'admin']);
        });
        // CI-only machine routes are deliberately NOT in the browser web
        // group: no session/CSRF cookie is minted or accepted. Every request
        // is instead authenticated using the ephemeral signed test key.
        if (getenv('GITHUB_ACTIONS') === 'true'
            && getenv('PORTAL_PREVIEW_LOOPBACK_TEST') === '1') {
            Route::prefix('_preview/portal/lab-s2s')->group(function(): void {
                Route::get('orders/{id}',
                    [\App\Http\Controllers\PerformanceS2SLabController::class,'source']);
                Route::post('orders/{id}/decisions',
                    [\App\Http\Controllers\PerformanceS2SLabController::class,'persist']);
                Route::post('orders/{id}/diagnostic-plan',
                    [\App\Http\Controllers\PerformanceS2SLabController::class,'persistDiagnosticPlan']);
                Route::post('orders/{id}/channel-plans',
                    [\App\Http\Controllers\PerformanceS2SLabController::class,'persistChannelPlan']);
                Route::post('orders/{id}/channel-drafts',
                    [\App\Http\Controllers\PerformanceS2SLabController::class,'persistChannelDraft']);
                Route::post('orders/{id}/internal-draft',
                    [\App\Http\Controllers\PerformanceS2SLabController::class,'persistInternalDraft']);
                Route::post('orders/{id}/monitoring-samples',
                    [\App\Http\Controllers\PerformanceS2SLabController::class,'persistMonitoringSamples']);
                Route::post('orders/{id}/improvement-proposal',
                    [\App\Http\Controllers\PerformanceS2SLabController::class,'persistOfflineImprovement']);
                Route::post('orders/{id}/offline-application',
                    [\App\Http\Controllers\PerformanceS2SLabController::class,'persistOfflineApplication']);
            });
        }
        $this->app['router']->getRoutes()->refreshNameLookups();
    }
}
