/**
 * EVES ARTS Academy mail relay (Google Apps Script web app). See apps/core/mail_relay.py.
 *
 * Sends one transactional message per signed request from this Google account with MailApp.
 * The shared key (32 characters or more) is RELAY_KEY_IN_CODE, filled only in the copy that
 * deploy/academy/mail-relay/prepare.ps1 writes to build/ (never committed), or the script property RELAY_KEY. Deploy as a web app that executes as the
 * account owner and that anyone can reach: the signature, not Google sign-in, decides who may send.
 * Nothing about a message is logged or stored except its Message-ID, kept six hours to stop duplicates.
 */
var RELAY_KEY_IN_CODE = '';
var MAX_AGE_SECONDS = 600;
var SEEN_SECONDS = 21600;

function answer_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

function hex_(bytes) {
  return bytes.map(function (b) { return ('0' + (b & 0xff).toString(16)).slice(-2); }).join('');
}

function sameText_(a, b) {
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  var diff = 0;
  for (var i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

function doPost(e) {
  try {
    var key = PropertiesService.getScriptProperties().getProperty('RELAY_KEY') || RELAY_KEY_IN_CODE;
    if (!key || key.length < 32) return answer_({ ok: false, code: 'not_configured' });
    var envelope = JSON.parse(e.postData.contents);
    var expected = hex_(Utilities.computeHmacSha256Signature(envelope.payload, key, Utilities.Charset.UTF_8));
    if (!sameText_(expected, envelope.sig)) return answer_({ ok: false, code: 'bad_signature' });
    var p = JSON.parse(envelope.payload);
    if (Math.abs(Date.now() / 1000 - p.ts) > MAX_AGE_SECONDS) return answer_({ ok: false, code: 'stale' });
    if (p.ping) return answer_({ ok: true, remaining: MailApp.getRemainingDailyQuota() });

    if (!/^[^\s@,;<>]+@[^\s@,;<>]+\.[^\s@,;<>]+$/.test(p.to || '') || !p.subject) return answer_({ ok: false, code: 'invalid' });
    var lock = LockService.getScriptLock();
    if (!lock.tryLock(30000)) return answer_({ ok: false, code: 'busy' });
    try {
      var cache = CacheService.getScriptCache();
      var seenKey = p.id ? 'sent:' + hex_(Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, p.id)) : '';
      if (seenKey && cache.get(seenKey)) return answer_({ ok: true, duplicate: true });
      if (MailApp.getRemainingDailyQuota() < 1) return answer_({ ok: false, code: 'quota' });

      var options = { name: p.name || '', htmlBody: p.html || undefined };
      if (p.replyTo) options.replyTo = p.replyTo;
      var inline = {}, files = [], hasInline = false;
      (p.parts || []).forEach(function (part) {
        var blob = Utilities.newBlob(Utilities.base64Decode(part.data), part.type, part.name);
        if (part.cid) { inline[part.cid] = blob; hasInline = true; } else { files.push(blob); }
      });
      if (hasInline) options.inlineImages = inline;
      if (files.length) options.attachments = files;
      MailApp.sendEmail(p.to, p.subject, p.text || '', options);
      if (seenKey) cache.put(seenKey, '1', SEEN_SECONDS);
      return answer_({ ok: true, remaining: MailApp.getRemainingDailyQuota() });
    } finally {
      lock.releaseLock();
    }
  } catch (err) {
    var text = String(err && err.message || err);
    if (/too many times|quota|limit/i.test(text)) return answer_({ ok: false, code: 'quota' });
    if (/invalid email|recipient/i.test(text)) return answer_({ ok: false, code: 'recipient_refused' });
    return answer_({ ok: false, code: 'error' });
  }
}
