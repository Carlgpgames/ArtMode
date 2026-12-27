(function () {
  'use strict';
  var target = 'org.tizen.art-app';
  var state = 'new', sequence = 0, timer;
  var panel = document.getElementById('panel');
  function message(text) {
    clearTimeout(timer);
    state = 'idle';
    document.getElementById('message').textContent = text;
    panel.hidden = false;
  }
  function exit() {
    if (state === 'closing') return;
    state = 'closing';
    clearTimeout(timer);
    sequence++;
    try { window.tizen.application.getCurrentApplication().exit(); }
    catch (e) { message('Press Home to leave the launcher.'); }
  }
  function handoff() {
    // Never relaunch on return, including when the TV suspends this widget.
    if (state === 'accepted' && document.hidden) exit();
  }
  function start() {
    if (document.hidden || (state !== 'new' && state !== 'idle')) return;
    var id = ++sequence;
    panel.hidden = true;
    state = 'pending';
    function error(e) {
      if (id !== sequence || state !== 'pending') return;
      var errors = {
        NotFoundError: 'The Samsung Art app was not found on this TV.',
        SecurityError: 'The TV denied permission to open the Art app.',
        NotSupportedError: 'This TV does not support launching the Art app directly.'
      };
      message(e && Object.prototype.hasOwnProperty.call(errors,e.name) ? errors[e.name] :
        'Unable to open the Samsung Art app.');
    }
    timer = setTimeout(function () {
      if (id !== sequence) return;
      if (document.hidden) {exit();return;}
      message('The Art app did not open within eight seconds.');
    },8000);
    try {
      var manager = window.tizen && window.tizen.application;
      if (!manager || typeof manager.launch !== 'function') {error({name:'NotSupportedError'});return;}
      manager.launch(target,function () {
        if (id !== sequence || state !== 'pending') return;
        state = 'accepted';
        handoff();
      },error);
    } catch (e) {error(e);}
  }
  document.addEventListener('visibilitychange',function () {
    if (document.hidden) {handoff();return;}
    if (state === 'new') start();
    else if (state === 'closing') message('You have left the Art app.');
  });
  document.addEventListener('keydown',function (event) {
    if (event.repeat || document.hidden) return;
    if (event.keyCode === 10009 || event.keyCode === 27) {
      event.preventDefault();
      exit();
    } else if (event.keyCode === 13 && state === 'idle') {
      event.preventDefault();
      start();
    }
  });
  start();
})();
