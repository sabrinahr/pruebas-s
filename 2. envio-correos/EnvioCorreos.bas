Attribute VB_Name = "EnvioCorreos"
Option Explicit

' ============================================================
'  Envío de correos desde Excel vía Outlook
'  Hoja: "Envios"  |  Modo en C3: "Mostrar" o "Enviar"
'  Datos desde la fila 7:
'   A: N°   B: Nombre   C: Correo (Para)   D: CC
'   E: Asunto   F: Mensaje   G: Adjuntos (rutas separadas por ;)
'   H: Estado   I: Fecha/Hora
'  Use {Nombre} en el Asunto o Mensaje para personalizar.
' ============================================================

Private Const HOJA As String = "Envios"
Private Const CELDA_MODO As String = "C3"
Private Const FILA_INICIO As Long = 7

Public Sub EnviarCorreos()
    Dim ws As Worksheet, olApp As Object, olMail As Object
    Dim ultimaFila As Long, fila As Long
    Dim modo As String, pendientes As Long, ok As Long, errores As Long
    Dim nombre As String, para As String, cc As String
    Dim asunto As String, mensaje As String, adjuntos As String
    Dim estado As String, errMsg As String

    Set ws = ThisWorkbook.Worksheets(HOJA)
    modo = LCase$(Trim$(ws.Range(CELDA_MODO).Value))
    If modo <> "mostrar" And modo <> "enviar" Then
        MsgBox "En " & CELDA_MODO & " escribe 'Mostrar' o 'Enviar'.", vbExclamation
        Exit Sub
    End If

    ultimaFila = ws.Cells(ws.Rows.Count, "C").End(xlUp).Row
    If ultimaFila < FILA_INICIO Then
        MsgBox "No hay destinatarios en la lista.", vbInformation
        Exit Sub
    End If

    ' Contar pendientes
    For fila = FILA_INICIO To ultimaFila
        If Trim$(ws.Cells(fila, "C").Value) <> "" And _
           LCase$(Trim$(ws.Cells(fila, "H").Value)) <> "enviado" Then
            pendientes = pendientes + 1
        End If
    Next fila
    If pendientes = 0 Then
        MsgBox "Todos los correos ya figuran como Enviado.", vbInformation
        Exit Sub
    End If

    If modo = "enviar" Then
        If MsgBox("Se van a ENVIAR " & pendientes & " correo(s) directamente." & vbCrLf & _
                  "¿Continuar?", vbYesNo + vbQuestion, "Confirmar envío") <> vbYes Then Exit Sub
    End If

    On Error Resume Next
    Set olApp = GetObject(, "Outlook.Application")
    If olApp Is Nothing Then Set olApp = CreateObject("Outlook.Application")
    On Error GoTo 0
    If olApp Is Nothing Then
        MsgBox "No se pudo abrir Outlook. Verifica que esté instalado y configurado.", vbCritical
        Exit Sub
    End If

    Application.ScreenUpdating = False

    For fila = FILA_INICIO To ultimaFila
        para = Trim$(ws.Cells(fila, "C").Value)
        estado = LCase$(Trim$(ws.Cells(fila, "H").Value))

        If para <> "" And estado <> "enviado" Then
            nombre = Trim$(ws.Cells(fila, "B").Value)
            cc = Trim$(ws.Cells(fila, "D").Value)
            asunto = Replace(ws.Cells(fila, "E").Value, "{Nombre}", nombre)
            mensaje = Replace(ws.Cells(fila, "F").Value, "{Nombre}", nombre)
            adjuntos = Trim$(ws.Cells(fila, "G").Value)
            errMsg = ""

            If InStr(para, "@") = 0 Then
                errMsg = "Correo inválido"
            Else
                errMsg = ValidarAdjuntos(adjuntos)
            End If

            If errMsg = "" Then
                On Error Resume Next
                Set olMail = olApp.CreateItem(0)
                With olMail
                    .To = para
                    If cc <> "" Then .CC = cc
                    .Subject = asunto
                    .Display                       ' carga la firma por defecto
                    .HTMLBody = TextoAHtml(mensaje) & .HTMLBody
                    AgregarAdjuntos olMail, adjuntos
                    If modo = "enviar" Then .Send
                End With
                If Err.Number <> 0 Then errMsg = Err.Description
                Err.Clear
                On Error GoTo 0
                Set olMail = Nothing
            End If

            If errMsg = "" Then
                ws.Cells(fila, "H").Value = IIf(modo = "enviar", "Enviado", "Mostrado")
                ws.Cells(fila, "I").Value = Now
                ok = ok + 1
            Else
                ws.Cells(fila, "H").Value = "Error: " & errMsg
                ws.Cells(fila, "I").Value = Now
                errores = errores + 1
            End If
        End If
    Next fila

    Application.ScreenUpdating = True
    MsgBox IIf(modo = "enviar", "Enviados: ", "Abiertos para revisar: ") & ok & vbCrLf & _
           "Con error: " & errores, vbInformation, "Resultado"
End Sub

Public Sub LimpiarEstados()
    Dim ws As Worksheet, ultimaFila As Long
    Set ws = ThisWorkbook.Worksheets(HOJA)
    ultimaFila = ws.Cells(ws.Rows.Count, "C").End(xlUp).Row
    If ultimaFila < FILA_INICIO Then Exit Sub
    If MsgBox("¿Borrar los estados y fechas para poder reenviar?", vbYesNo + vbQuestion) = vbYes Then
        ws.Range("H" & FILA_INICIO & ":I" & ultimaFila).ClearContents
    End If
End Sub

Private Function ValidarAdjuntos(ByVal lista As String) As String
    Dim partes() As String, i As Long, ruta As String
    If lista = "" Then Exit Function
    partes = Split(lista, ";")
    For i = LBound(partes) To UBound(partes)
        ruta = Trim$(partes(i))
        If ruta <> "" Then
            If Dir(ruta) = "" Then
                ValidarAdjuntos = "No existe el adjunto: " & ruta
                Exit Function
            End If
        End If
    Next i
End Function

Private Sub AgregarAdjuntos(ByVal mail As Object, ByVal lista As String)
    Dim partes() As String, i As Long, ruta As String
    If lista = "" Then Exit Sub
    partes = Split(lista, ";")
    For i = LBound(partes) To UBound(partes)
        ruta = Trim$(partes(i))
        If ruta <> "" Then mail.Attachments.Add ruta
    Next i
End Sub

Private Function TextoAHtml(ByVal txt As String) As String
    txt = Replace(txt, "&", "&amp;")
    txt = Replace(txt, "<", "&lt;")
    txt = Replace(txt, ">", "&gt;")
    txt = Replace(txt, vbCrLf, "<br>")
    txt = Replace(txt, vbLf, "<br>")
    TextoAHtml = "<div style='font-family:Calibri,Arial;font-size:11pt'>" & txt & "</div><br>"
End Function
