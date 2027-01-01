;; The work of echo.py as a program: a request of ping comes to the standard input, and the reply goes to the standard output.
;;
;;     printf '\x08\0\xe5\xca\x12\x34\0\1' | wasmtime echo.wat | xxd
;;
;; The circuit needs no memory for the message, as the bits go by. Here all of it has to be there first.

(module
  (import "wasi_snapshot_preview1" "fd_read" (func $read (param i32 i32 i32 i32) (result i32)))
  (import "wasi_snapshot_preview1" "fd_write" (func $write (param i32 i32 i32 i32) (result i32)))
  (memory (export "memory") 1)
  ;; Where the message is, at 16, and how much room there is for it. At 8 is the number of bytes that came or went.
  (data (i32.const 0) "\10\00\00\00\f0\ff\00\00")

  (func $echo (param $si i32) (local $sum i32)
    local.get $si
    i32.const 0
    i32.store8              ;; the type
    local.get $si
    local.get $si
    i32.load16_u offset=2
    i32.const 8
    i32.add                 ;; the checksum
    local.tee $sum
    local.get $sum
    i32.const 16
    i32.shr_u               ;; the carry
    i32.add
    i32.store16 offset=2)

  (func (export "_start")
    (drop (call $read (i32.const 0) (i32.const 0) (i32.const 1) (i32.const 8)))
    (call $echo (i32.const 16))
    (i32.store (i32.const 4) (i32.load (i32.const 8)))
    (drop (call $write (i32.const 1) (i32.const 0) (i32.const 1) (i32.const 8)))))
