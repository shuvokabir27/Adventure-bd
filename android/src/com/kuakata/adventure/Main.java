package com.kuakata.adventure;
import android.app.Activity;
import android.content.pm.PackageInfo;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.util.Log;
import android.hardware.input.InputManager;
import android.os.Handler;
import android.os.Looper;
import android.view.InputDevice;
import android.view.KeyEvent;
import android.view.MotionEvent;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.view.WindowManager;
import android.webkit.*;
import android.widget.Toast;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Map;
/* the game, all of it inside the app, shown by the phone's own web engine */
public class Main extends Activity {
  static final String HOST = "appassets.androidplatform.net", START = "https://" + HOST + "/index.html";
  WebView w; long back = 0, at = 0; int gone = 0;
  static String mime(String p) {
    if (p.endsWith(".html")) return "text/html"; if (p.endsWith(".js")) return "text/javascript"; if (p.endsWith(".json")) return "application/json";
    if (p.endsWith(".css")) return "text/css"; if (p.endsWith(".jpg")) return "image/jpeg"; if (p.endsWith(".png")) return "image/png"; if (p.endsWith(".webp")) return "image/webp"; if (p.endsWith(".mp4")) return "video/mp4";
    if (p.endsWith(".woff2")) return "font/woff2"; return "application/octet-stream";
  }
  WebResourceResponse none() { return new WebResourceResponse("text/plain", "utf-8", 404, "Not Found", new HashMap<String, String>(), new java.io.ByteArrayInputStream(new byte[0])); }
  void make() {
    w = new WebView(this); w.setBackgroundColor(Color.rgb(11, 26, 22)); w.setOverScrollMode(View.OVER_SCROLL_NEVER); w.setHapticFeedbackEnabled(false); w.setOnLongClickListener(v -> true);
    WebSettings s = w.getSettings(); s.setJavaScriptEnabled(true); s.setDomStorageEnabled(true); s.setMediaPlaybackRequiresUserGesture(false); s.setTextZoom(100); s.setSupportZoom(false); s.setAllowFileAccess(false); s.setAllowContentAccess(false); s.setUseWideViewPort(true); s.setLoadWithOverviewMode(false);
    w.setWebViewClient(new WebViewClient() {
      @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest r) {
        Uri u = r.getUrl(); if (!"https".equals(u.getScheme()) && !"http".equals(u.getScheme())) return null;
        if ("adventure-bd-server.kiksquad2.workers.dev".equals(u.getHost()) && "https".equals(u.getScheme()) && ("/api".equals(u.getPath()) || "/shop".equals(u.getPath()) || (u.getPath() != null && u.getPath().startsWith("/kuakata/bd/")))) return null; /* the player's profile, and the prices of the day */ if (!HOST.equals(u.getHost())) return none();
        String p = u.getPath(); p = p == null || p.length() < 2 ? "index.html" : p.substring(1);
        try { InputStream in = getAssets().open("www/" + p); Map<String, String> h = new HashMap<>(); h.put("Cache-Control", "no-store"); String m = mime(p); return new WebResourceResponse(m, m.startsWith("text/") || m.endsWith("json") ? "utf-8" : null, 200, "OK", h, in); }
        catch (Exception e) { return none(); }
      }
      @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest r) { Uri u = r.getUrl(); if (HOST.equals(u.getHost())) return false;
        /* the page about privacy opens in the browser of the phone; nothing else leads out of the game */
        if ("https".equals(u.getScheme()) && "adventure-bd-server.kiksquad2.workers.dev".equals(u.getHost()) && ("/privacy".equals(u.getPath()) || "/delete-account".equals(u.getPath()))) try { startActivity(new android.content.Intent(android.content.Intent.ACTION_VIEW, u)); } catch (Exception e) { Toast.makeText(Main.this, "ব্রাউজার পাওয়া গেল না", Toast.LENGTH_SHORT).show(); }
        return true; }
      /* the phone took the memory back: start again instead of closing */
      @Override public boolean onRenderProcessGone(WebView v, RenderProcessGoneDetail d) {
        if (v != w) return true; w.destroy(); long n = System.currentTimeMillis(); gone = n - at > 120000 ? 1 : gone + 1; at = n;
        if (gone > 2) { Toast.makeText(getApplicationContext(), "গেম চালানো গেল না। অন্য অ্যাপ বন্ধ করে আবার চেষ্টা করুন", Toast.LENGTH_LONG).show(); finish(); return true; }
        make(); Toast.makeText(Main.this, "ফোনের মেমরি কম পড়েছিল, গেম আবার চালু হচ্ছে", Toast.LENGTH_LONG).show(); return true; }
    });
    w.setWebChromeClient(new WebChromeClient() { @Override public boolean onConsoleMessage(ConsoleMessage m) { Log.i("KUAKATA", m.messageLevel() + " " + m.message() + " @" + m.lineNumber()); return true; } });
    setContentView(w); w.loadUrl(START); w.requestFocus();
  }
  @Override protected void onCreate(Bundle b) {
    super.onCreate(b); getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    if (Build.VERSION.SDK_INT >= 28) { WindowManager.LayoutParams a = getWindow().getAttributes(); a.layoutInDisplayCutoutMode = Build.VERSION.SDK_INT >= 30 ? WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_ALWAYS : WindowManager.LayoutParams.LAYOUT_IN_DISPLAY_CUTOUT_MODE_SHORT_EDGES; getWindow().setAttributes(a); }
    setVolumeControlStream(android.media.AudioManager.STREAM_MUSIC); make(); full(); old(); pads();
    if (Build.VERSION.SDK_INT >= 33) getOnBackInvokedDispatcher().registerOnBackInvokedCallback(0, this::goBack);
  }
  /* an engine from before 2022 lays the screen out wrongly */
  void old() { try { PackageInfo p = WebView.getCurrentWebViewPackage(); int v = Integer.parseInt(p.versionName.split("\\.")[0]); if (v < 106) Toast.makeText(this, "প্লে স্টোর থেকে Android System WebView আপডেট করুন, না হলে গেম ঠিকমতো দেখাবে না", Toast.LENGTH_LONG).show(); } catch (Exception e) { } }
  void full() {
    if (Build.VERSION.SDK_INT >= 30) { getWindow().setDecorFitsSystemWindows(false); WindowInsetsController c = getWindow().getInsetsController(); if (c != null) { c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE); c.hide(WindowInsets.Type.systemBars()); } }
    else getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY | View.SYSTEM_UI_FLAG_FULLSCREEN | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION | View.SYSTEM_UI_FLAG_LAYOUT_STABLE | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION);
  }
  /* ---- a game controller: read here and handed to the game in the standard order, so that no web engine turns its buttons into something else ---- */
  final float[] ax = new float[4], bt = new float[40]; final Handler hd = new Handler(Looper.getMainLooper()); long sent = 0; boolean tr = false; /* the triggers say how far they are pressed */ boolean due = false; int pad = -1; String pn = "";
  final Runnable tell = () -> { due = false; sent = System.currentTimeMillis(); if (w == null) return; StringBuilder b = new StringBuilder("window.kkPadN&&kkPadN('").append(pn).append("',["); for (int i = 0; i < 4; i++) b.append(i > 0 ? "," : "").append(Math.round(ax[i] * 1000) / 1000f); b.append("],["); for (int i = 0; i < 40; i++) b.append(i > 0 ? "," : "").append(Math.round(bt[i] * 100) / 100f); w.evaluateJavascript(b.append("])").toString(), null); };
  void push() { if (due) return; due = true; hd.postDelayed(tell, Math.max(0, 12 - (System.currentTimeMillis() - sent))); }
  static boolean isPad(int s) { return (s & InputDevice.SOURCE_GAMEPAD) == InputDevice.SOURCE_GAMEPAD || (s & InputDevice.SOURCE_JOYSTICK) == InputDevice.SOURCE_JOYSTICK; }
  static int slot(int k) {
    switch (k) { case KeyEvent.KEYCODE_BUTTON_A: return 0; case KeyEvent.KEYCODE_BUTTON_B: return 1; case KeyEvent.KEYCODE_BUTTON_X: return 2; case KeyEvent.KEYCODE_BUTTON_Y: return 3; case KeyEvent.KEYCODE_BUTTON_L1: return 4; case KeyEvent.KEYCODE_BUTTON_R1: return 5; case KeyEvent.KEYCODE_BUTTON_L2: return 6; case KeyEvent.KEYCODE_BUTTON_R2: return 7;
      case KeyEvent.KEYCODE_BUTTON_SELECT: return 8; case KeyEvent.KEYCODE_BUTTON_START: return 9; case KeyEvent.KEYCODE_BUTTON_THUMBL: return 10; case KeyEvent.KEYCODE_BUTTON_THUMBR: return 11; case KeyEvent.KEYCODE_DPAD_UP: return 12; case KeyEvent.KEYCODE_DPAD_DOWN: return 13; case KeyEvent.KEYCODE_DPAD_LEFT: return 14; case KeyEvent.KEYCODE_DPAD_RIGHT: return 15; case KeyEvent.KEYCODE_BUTTON_MODE: return 16; case KeyEvent.KEYCODE_BUTTON_1: return 17; case KeyEvent.KEYCODE_BUTTON_C: return 18; case KeyEvent.KEYCODE_BUTTON_Z: return 19; case KeyEvent.KEYCODE_BACK: return 1; case KeyEvent.KEYCODE_DPAD_CENTER: return 0; }
    if (k >= KeyEvent.KEYCODE_BUTTON_2 && k <= KeyEvent.KEYCODE_BUTTON_16) return 20 + k - KeyEvent.KEYCODE_BUTTON_2; /* a pad that Android does not know by name: taught on the page */
    return -1; }
  void name(InputDevice d) { if (d != null && d.getId() != pad) { pad = d.getId(); pn = d.getName().replaceAll("[^A-Za-z0-9 _.-]", ""); } }
  @Override public boolean dispatchKeyEvent(KeyEvent e) {
    if (KeyEvent.isGamepadButton(e.getKeyCode()) || isPad(e.getSource()) || (e.getDevice() != null && !e.getDevice().isVirtual() && isPad(e.getDevice().getSources()) && slot(e.getKeyCode()) >= 0)) { int i = slot(e.getKeyCode()); if (i >= 0) { name(e.getDevice()); if (tr && (i == 6 || i == 7)) return true; if (e.getAction() == KeyEvent.ACTION_DOWN) { if (bt[i] < .5f) bt[i] = 1; } else if (e.getAction() == KeyEvent.ACTION_UP) bt[i] = 0; push(); return true; }
    }
    return super.dispatchKeyEvent(e); }
  static float axis(MotionEvent e, int a) { return e.getAxisValue(a); /* nought where there is none */ }
  static boolean hasAxis(InputDevice d, int a) { return d != null && d.getMotionRange(a) != null; }
  @Override public boolean dispatchGenericMotionEvent(MotionEvent e) {
    if ((e.getSource() & InputDevice.SOURCE_JOYSTICK) != InputDevice.SOURCE_JOYSTICK || e.getAction() != MotionEvent.ACTION_MOVE) return super.dispatchGenericMotionEvent(e);
    name(e.getDevice()); ax[0] = axis(e, MotionEvent.AXIS_X); ax[1] = axis(e, MotionEvent.AXIS_Y); ax[2] = axis(e, MotionEvent.AXIS_Z); ax[3] = axis(e, MotionEvent.AXIS_RZ);
    InputDevice d = e.getDevice(); boolean lt = hasAxis(d, MotionEvent.AXIS_LTRIGGER) || hasAxis(d, MotionEvent.AXIS_BRAKE);
    if (lt) { tr = true; bt[6] = Math.max(axis(e, MotionEvent.AXIS_LTRIGGER), axis(e, MotionEvent.AXIS_BRAKE)); bt[7] = Math.max(axis(e, MotionEvent.AXIS_RTRIGGER), axis(e, MotionEvent.AXIS_GAS)); }
    else if (hasAxis(d, MotionEvent.AXIS_RX) && hasAxis(d, MotionEvent.AXIS_RY) && hasAxis(d, MotionEvent.AXIS_Z)) { tr = true; bt[6] = (axis(e, MotionEvent.AXIS_RX) + 1) / 2; bt[7] = (axis(e, MotionEvent.AXIS_RY) + 1) / 2; }
    if (hasAxis(d, MotionEvent.AXIS_HAT_X)) { float x = axis(e, MotionEvent.AXIS_HAT_X), y = axis(e, MotionEvent.AXIS_HAT_Y); bt[12] = y < -.5f ? 1 : 0; bt[13] = y > .5f ? 1 : 0; bt[14] = x < -.5f ? 1 : 0; bt[15] = x > .5f ? 1 : 0; }
    push(); return true; }
  /* a pad that was there before the game: told again and again until the game has heard */
  final Runnable look = new Runnable() { public void run() { if (pad >= 0 && InputDevice.getDevice(pad) == null) pad = -1; if (pad < 0) for (int id : InputDevice.getDeviceIds()) { InputDevice d = InputDevice.getDevice(id); if (d != null && !d.isVirtual() && isPad(d.getSources())) { name(d); break; } } if (pad >= 0) push(); hd.postDelayed(this, 1500); } };
  void pads() { hd.post(look); ((InputManager) getSystemService(INPUT_SERVICE)).registerInputDeviceListener(new InputManager.InputDeviceListener() {
      @Override public void onInputDeviceAdded(int id) { InputDevice d = InputDevice.getDevice(id); if (d != null && !d.isVirtual() && isPad(d.getSources())) { name(d); push(); } }
      @Override public void onInputDeviceChanged(int id) { }
      @Override public void onInputDeviceRemoved(int id) { if (id != pad) return; pad = -1; tr = false; java.util.Arrays.fill(ax, 0); java.util.Arrays.fill(bt, 0); hd.removeCallbacks(tell); due = false; if (w != null) w.evaluateJavascript("window.kkPadN&&kkPadN(null)", null); } }, hd); }
  @Override public void onWindowFocusChanged(boolean f) { super.onWindowFocusChanged(f); if (f) full(); }
  void goBack() { w.evaluateJavascript("window.appBack?appBack():'exit'", r -> { if (r != null && r.contains("exit")) { long n = System.currentTimeMillis(); if (n - back < 2500) finish(); else { back = n; Toast.makeText(this, "বের হতে আবার চাপুন", Toast.LENGTH_SHORT).show(); } } }); }
  @SuppressWarnings("deprecation") @Override public void onBackPressed() { goBack(); }
  @Override protected void onPause() { super.onPause(); w.evaluateJavascript("window.appPause&&appPause()", null); w.onPause(); }
  @Override protected void onResume() { super.onResume(); w.onResume(); full(); }
  @Override protected void onDestroy() { super.onDestroy(); w.destroy(); }
}
