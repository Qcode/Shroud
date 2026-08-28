# Copyright (c) ZeroC, Inc.

# slice2py version 3.8.1

from __future__ import annotations
import IcePy

from Ellisys.Platform.NetworkRemoteControl.Analyzer.AddMarker import _Ellisys_Platform_NetworkRemoteControl_Analyzer_AddMarker_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.AnalyzerRemoteControl_forward import _Ellisys_Platform_NetworkRemoteControl_Analyzer_AnalyzerRemoteControlPrx_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.AppInfo import _Ellisys_Platform_NetworkRemoteControl_Analyzer_AppInfo_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.ByteArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_ByteArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.ByteArrays import _Ellisys_Platform_NetworkRemoteControl_Analyzer_ByteArrays_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.ExportOptionArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_ExportOptionArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.GetMarkerArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_GetMarkerArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.HandleArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_HandleArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.LogicSignalTransitionType import _Ellisys_Platform_NetworkRemoteControl_Analyzer_LogicSignalTransitionType_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.MessageSeverity import _Ellisys_Platform_NetworkRemoteControl_Analyzer_MessageSeverity_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.OperationFailed import _Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.RecordingStatus import _Ellisys_Platform_NetworkRemoteControl_Analyzer_RecordingStatus_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.RunningTaskArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_RunningTaskArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.StringArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.TimeArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_TimeArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.TraceFileInfo import _Ellisys_Platform_NetworkRemoteControl_Analyzer_TraceFileInfo_t

from Ice.Object import Object

from Ice.ObjectPrx import ObjectPrx
from Ice.ObjectPrx import checkedCast
from Ice.ObjectPrx import checkedCastAsync
from Ice.ObjectPrx import uncheckedCast

from Ice.OperationMode import OperationMode

from abc import ABC
from abc import abstractmethod

from typing import TYPE_CHECKING
from typing import overload

if TYPE_CHECKING:
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.AddMarker import AddMarker
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.AppInfo import AppInfo
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.ExportOption import ExportOption
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.GetMarker import GetMarker
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.LogicSignalTransitionType import LogicSignalTransitionType
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.MessageSeverity import MessageSeverity
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.RecordingStatus import RecordingStatus
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.RunningTask import RunningTask
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.TraceFileInfo import TraceFileInfo
    from Ice.Current import Current
    from collections.abc import Awaitable
    from collections.abc import Buffer
    from collections.abc import Sequence


class AnalyzerRemoteControlPrx(ObjectPrx):
    """
    Notes
    -----
        The Slice compiler generated this proxy class from Slice interface ``::Ellisys::Platform::NetworkRemoteControl::Analyzer::AnalyzerRemoteControl``.
    """

    def GetAppInfo(self, context: dict[str, str] | None = None) -> AppInfo:
        return AnalyzerRemoteControl._op_GetAppInfo.invoke(self, ((), context))

    def GetAppInfoAsync(self, context: dict[str, str] | None = None) -> Awaitable[AppInfo]:
        return AnalyzerRemoteControl._op_GetAppInfo.invokeAsync(self, ((), context))

    def ExitApp(self, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_ExitApp.invoke(self, ((), context))

    def ExitAppAsync(self, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_ExitApp.invokeAsync(self, ((), context))

    def GetAvailableDataSources(self, context: dict[str, str] | None = None) -> list[str]:
        return AnalyzerRemoteControl._op_GetAvailableDataSources.invoke(self, ((), context))

    def GetAvailableDataSourcesAsync(self, context: dict[str, str] | None = None) -> Awaitable[list[str]]:
        return AnalyzerRemoteControl._op_GetAvailableDataSources.invokeAsync(self, ((), context))

    def SelectDataSource(self, dataSourceUniqueId: str, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_SelectDataSource.invoke(self, ((dataSourceUniqueId, ), context))

    def SelectDataSourceAsync(self, dataSourceUniqueId: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_SelectDataSource.invokeAsync(self, ((dataSourceUniqueId, ), context))

    def GetSelectedDataSource(self, context: dict[str, str] | None = None) -> str:
        return AnalyzerRemoteControl._op_GetSelectedDataSource.invoke(self, ((), context))

    def GetSelectedDataSourceAsync(self, context: dict[str, str] | None = None) -> Awaitable[str]:
        return AnalyzerRemoteControl._op_GetSelectedDataSource.invokeAsync(self, ((), context))

    def IsRecording(self, context: dict[str, str] | None = None) -> bool:
        return AnalyzerRemoteControl._op_IsRecording.invoke(self, ((), context))

    def IsRecordingAsync(self, context: dict[str, str] | None = None) -> Awaitable[bool]:
        return AnalyzerRemoteControl._op_IsRecording.invokeAsync(self, ((), context))

    def GetRecordingStatus(self, context: dict[str, str] | None = None) -> RecordingStatus:
        return AnalyzerRemoteControl._op_GetRecordingStatus.invoke(self, ((), context))

    def GetRecordingStatusAsync(self, context: dict[str, str] | None = None) -> Awaitable[RecordingStatus]:
        return AnalyzerRemoteControl._op_GetRecordingStatus.invokeAsync(self, ((), context))

    def StartRecording(self, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_StartRecording.invoke(self, ((), context))

    def StartRecordingAsync(self, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_StartRecording.invokeAsync(self, ((), context))

    def StopRecordingAndSaveTraceFile(self, filename: str, overwrite: bool, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_StopRecordingAndSaveTraceFile.invoke(self, ((filename, overwrite), context))

    def StopRecordingAndSaveTraceFileAsync(self, filename: str, overwrite: bool, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_StopRecordingAndSaveTraceFile.invokeAsync(self, ((filename, overwrite), context))

    def AbortRecordingAndDiscardTraceFile(self, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_AbortRecordingAndDiscardTraceFile.invoke(self, ((), context))

    def AbortRecordingAndDiscardTraceFileAsync(self, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_AbortRecordingAndDiscardTraceFile.invokeAsync(self, ((), context))

    def GetRecordingOptions(self, relevantOnly: bool, context: dict[str, str] | None = None) -> str:
        return AnalyzerRemoteControl._op_GetRecordingOptions.invoke(self, ((relevantOnly, ), context))

    def GetRecordingOptionsAsync(self, relevantOnly: bool, context: dict[str, str] | None = None) -> Awaitable[str]:
        return AnalyzerRemoteControl._op_GetRecordingOptions.invokeAsync(self, ((relevantOnly, ), context))

    def ConfigureRecordingOptions(self, options: str, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_ConfigureRecordingOptions.invoke(self, ((options, ), context))

    def ConfigureRecordingOptionsAsync(self, options: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_ConfigureRecordingOptions.invokeAsync(self, ((options, ), context))

    def InsertMessage(self, severity: MessageSeverity, message: str, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_InsertMessage.invoke(self, ((severity, message), context))

    def InsertMessageAsync(self, severity: MessageSeverity, message: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_InsertMessage.invokeAsync(self, ((severity, message), context))

    def IsLoading(self, context: dict[str, str] | None = None) -> bool:
        return AnalyzerRemoteControl._op_IsLoading.invoke(self, ((), context))

    def IsLoadingAsync(self, context: dict[str, str] | None = None) -> Awaitable[bool]:
        return AnalyzerRemoteControl._op_IsLoading.invokeAsync(self, ((), context))

    def StartLoading(self, filename: str, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_StartLoading.invoke(self, ((filename, ), context))

    def StartLoadingAsync(self, filename: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_StartLoading.invokeAsync(self, ((filename, ), context))

    def GetTraceFileInfo(self, context: dict[str, str] | None = None) -> TraceFileInfo:
        return AnalyzerRemoteControl._op_GetTraceFileInfo.invoke(self, ((), context))

    def GetTraceFileInfoAsync(self, context: dict[str, str] | None = None) -> Awaitable[TraceFileInfo]:
        return AnalyzerRemoteControl._op_GetTraceFileInfo.invokeAsync(self, ((), context))

    def CloseTraceFile(self, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_CloseTraceFile.invoke(self, ((), context))

    def CloseTraceFileAsync(self, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_CloseTraceFile.invokeAsync(self, ((), context))

    def IsModified(self, context: dict[str, str] | None = None) -> bool:
        return AnalyzerRemoteControl._op_IsModified.invoke(self, ((), context))

    def IsModifiedAsync(self, context: dict[str, str] | None = None) -> Awaitable[bool]:
        return AnalyzerRemoteControl._op_IsModified.invokeAsync(self, ((), context))

    def SaveChanges(self, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_SaveChanges.invoke(self, ((), context))

    def SaveChangesAsync(self, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_SaveChanges.invokeAsync(self, ((), context))

    def AddMarkerOnSelectedOverviewItem(self, marker: AddMarker, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_AddMarkerOnSelectedOverviewItem.invoke(self, ((marker, ), context))

    def AddMarkerOnSelectedOverviewItemAsync(self, marker: AddMarker, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_AddMarkerOnSelectedOverviewItem.invokeAsync(self, ((marker, ), context))

    def AddMarkerAtTime(self, timeInPicoseconds: int, marker: AddMarker, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_AddMarkerAtTime.invoke(self, ((timeInPicoseconds, marker), context))

    def AddMarkerAtTimeAsync(self, timeInPicoseconds: int, marker: AddMarker, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_AddMarkerAtTime.invokeAsync(self, ((timeInPicoseconds, marker), context))

    def GetMarkers(self, context: dict[str, str] | None = None) -> list[GetMarker]:
        return AnalyzerRemoteControl._op_GetMarkers.invoke(self, ((), context))

    def GetMarkersAsync(self, context: dict[str, str] | None = None) -> Awaitable[list[GetMarker]]:
        return AnalyzerRemoteControl._op_GetMarkers.invokeAsync(self, ((), context))

    def Export(self, outputFilename: str, exportName: str, exportOptions: Sequence[ExportOption], context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_Export.invoke(self, ((outputFilename, exportName, exportOptions), context))

    def ExportAsync(self, outputFilename: str, exportName: str, exportOptions: Sequence[ExportOption], context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_Export.invokeAsync(self, ((outputFilename, exportName, exportOptions), context))

    def GetAvailableOverviews(self, context: dict[str, str] | None = None) -> list[str]:
        return AnalyzerRemoteControl._op_GetAvailableOverviews.invoke(self, ((), context))

    def GetAvailableOverviewsAsync(self, context: dict[str, str] | None = None) -> Awaitable[list[str]]:
        return AnalyzerRemoteControl._op_GetAvailableOverviews.invokeAsync(self, ((), context))

    def GetSelectedOverview(self, context: dict[str, str] | None = None) -> str:
        return AnalyzerRemoteControl._op_GetSelectedOverview.invoke(self, ((), context))

    def GetSelectedOverviewAsync(self, context: dict[str, str] | None = None) -> Awaitable[str]:
        return AnalyzerRemoteControl._op_GetSelectedOverview.invokeAsync(self, ((), context))

    def SelectOverview(self, overviewName: str, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_SelectOverview.invoke(self, ((overviewName, ), context))

    def SelectOverviewAsync(self, overviewName: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_SelectOverview.invokeAsync(self, ((overviewName, ), context))

    def GetAvailableProtocolLayers(self, context: dict[str, str] | None = None) -> list[str]:
        return AnalyzerRemoteControl._op_GetAvailableProtocolLayers.invoke(self, ((), context))

    def GetAvailableProtocolLayersAsync(self, context: dict[str, str] | None = None) -> Awaitable[list[str]]:
        return AnalyzerRemoteControl._op_GetAvailableProtocolLayers.invokeAsync(self, ((), context))

    def GetSelectedProtocolLayer(self, context: dict[str, str] | None = None) -> str:
        return AnalyzerRemoteControl._op_GetSelectedProtocolLayer.invoke(self, ((), context))

    def GetSelectedProtocolLayerAsync(self, context: dict[str, str] | None = None) -> Awaitable[str]:
        return AnalyzerRemoteControl._op_GetSelectedProtocolLayer.invokeAsync(self, ((), context))

    def SelectProtocolLayer(self, protocolLayerName: str, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_SelectProtocolLayer.invoke(self, ((protocolLayerName, ), context))

    def SelectProtocolLayerAsync(self, protocolLayerName: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_SelectProtocolLayer.invokeAsync(self, ((protocolLayerName, ), context))

    def GetOverviewQuery(self, context: dict[str, str] | None = None) -> str:
        return AnalyzerRemoteControl._op_GetOverviewQuery.invoke(self, ((), context))

    def GetOverviewQueryAsync(self, context: dict[str, str] | None = None) -> Awaitable[str]:
        return AnalyzerRemoteControl._op_GetOverviewQuery.invokeAsync(self, ((), context))

    def SetOverviewQuery(self, query: str, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_SetOverviewQuery.invoke(self, ((query, ), context))

    def SetOverviewQueryAsync(self, query: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_SetOverviewQuery.invokeAsync(self, ((query, ), context))

    def OverviewRootItem(self, context: dict[str, str] | None = None) -> int:
        return AnalyzerRemoteControl._op_OverviewRootItem.invoke(self, ((), context))

    def OverviewRootItemAsync(self, context: dict[str, str] | None = None) -> Awaitable[int]:
        return AnalyzerRemoteControl._op_OverviewRootItem.invokeAsync(self, ((), context))

    def GetOverviewItemDescription(self, itemHandle: int, context: dict[str, str] | None = None) -> str:
        return AnalyzerRemoteControl._op_GetOverviewItemDescription.invoke(self, ((itemHandle, ), context))

    def GetOverviewItemDescriptionAsync(self, itemHandle: int, context: dict[str, str] | None = None) -> Awaitable[str]:
        return AnalyzerRemoteControl._op_GetOverviewItemDescription.invokeAsync(self, ((itemHandle, ), context))

    def GetOverviewItemsDescription(self, itemHandles: Sequence[int] | Buffer, context: dict[str, str] | None = None) -> list[str]:
        return AnalyzerRemoteControl._op_GetOverviewItemsDescription.invoke(self, ((itemHandles, ), context))

    def GetOverviewItemsDescriptionAsync(self, itemHandles: Sequence[int] | Buffer, context: dict[str, str] | None = None) -> Awaitable[list[str]]:
        return AnalyzerRemoteControl._op_GetOverviewItemsDescription.invokeAsync(self, ((itemHandles, ), context))

    def GetOverviewItemTimeInPicoseconds(self, itemHandle: int, context: dict[str, str] | None = None) -> int:
        return AnalyzerRemoteControl._op_GetOverviewItemTimeInPicoseconds.invoke(self, ((itemHandle, ), context))

    def GetOverviewItemTimeInPicosecondsAsync(self, itemHandle: int, context: dict[str, str] | None = None) -> Awaitable[int]:
        return AnalyzerRemoteControl._op_GetOverviewItemTimeInPicoseconds.invokeAsync(self, ((itemHandle, ), context))

    def GetOverviewItemsTimeInPicoseconds(self, itemHandles: Sequence[int] | Buffer, context: dict[str, str] | None = None) -> list[int]:
        return AnalyzerRemoteControl._op_GetOverviewItemsTimeInPicoseconds.invoke(self, ((itemHandles, ), context))

    def GetOverviewItemsTimeInPicosecondsAsync(self, itemHandles: Sequence[int] | Buffer, context: dict[str, str] | None = None) -> Awaitable[list[int]]:
        return AnalyzerRemoteControl._op_GetOverviewItemsTimeInPicoseconds.invokeAsync(self, ((itemHandles, ), context))

    def GetOverviewItemData(self, itemHandle: int, context: dict[str, str] | None = None) -> bytes:
        return AnalyzerRemoteControl._op_GetOverviewItemData.invoke(self, ((itemHandle, ), context))

    def GetOverviewItemDataAsync(self, itemHandle: int, context: dict[str, str] | None = None) -> Awaitable[bytes]:
        return AnalyzerRemoteControl._op_GetOverviewItemData.invokeAsync(self, ((itemHandle, ), context))

    def GetOverviewItemsData(self, itemHandles: Sequence[int] | Buffer, context: dict[str, str] | None = None) -> list[bytes]:
        return AnalyzerRemoteControl._op_GetOverviewItemsData.invoke(self, ((itemHandles, ), context))

    def GetOverviewItemsDataAsync(self, itemHandles: Sequence[int] | Buffer, context: dict[str, str] | None = None) -> Awaitable[list[bytes]]:
        return AnalyzerRemoteControl._op_GetOverviewItemsData.invokeAsync(self, ((itemHandles, ), context))

    def GetOverviewItemXmlReport(self, itemHandle: int, context: dict[str, str] | None = None) -> str:
        return AnalyzerRemoteControl._op_GetOverviewItemXmlReport.invoke(self, ((itemHandle, ), context))

    def GetOverviewItemXmlReportAsync(self, itemHandle: int, context: dict[str, str] | None = None) -> Awaitable[str]:
        return AnalyzerRemoteControl._op_GetOverviewItemXmlReport.invokeAsync(self, ((itemHandle, ), context))

    def GetOverviewItemsXmlReport(self, itemHandles: Sequence[int] | Buffer, context: dict[str, str] | None = None) -> list[str]:
        return AnalyzerRemoteControl._op_GetOverviewItemsXmlReport.invoke(self, ((itemHandles, ), context))

    def GetOverviewItemsXmlReportAsync(self, itemHandles: Sequence[int] | Buffer, context: dict[str, str] | None = None) -> Awaitable[list[str]]:
        return AnalyzerRemoteControl._op_GetOverviewItemsXmlReport.invokeAsync(self, ((itemHandles, ), context))

    def GetOverviewItemXmlReportFiltered(self, itemHandle: int, fieldNameFilters: Sequence[str], context: dict[str, str] | None = None) -> str:
        return AnalyzerRemoteControl._op_GetOverviewItemXmlReportFiltered.invoke(self, ((itemHandle, fieldNameFilters), context))

    def GetOverviewItemXmlReportFilteredAsync(self, itemHandle: int, fieldNameFilters: Sequence[str], context: dict[str, str] | None = None) -> Awaitable[str]:
        return AnalyzerRemoteControl._op_GetOverviewItemXmlReportFiltered.invokeAsync(self, ((itemHandle, fieldNameFilters), context))

    def GetOverviewItemsXmlReportFiltered(self, itemHandles: Sequence[int] | Buffer, fieldNameFilters: Sequence[str], context: dict[str, str] | None = None) -> list[str]:
        return AnalyzerRemoteControl._op_GetOverviewItemsXmlReportFiltered.invoke(self, ((itemHandles, fieldNameFilters), context))

    def GetOverviewItemsXmlReportFilteredAsync(self, itemHandles: Sequence[int] | Buffer, fieldNameFilters: Sequence[str], context: dict[str, str] | None = None) -> Awaitable[list[str]]:
        return AnalyzerRemoteControl._op_GetOverviewItemsXmlReportFiltered.invokeAsync(self, ((itemHandles, fieldNameFilters), context))

    def GetOverviewItemChildCount(self, itemHandle: int, context: dict[str, str] | None = None) -> int:
        return AnalyzerRemoteControl._op_GetOverviewItemChildCount.invoke(self, ((itemHandle, ), context))

    def GetOverviewItemChildCountAsync(self, itemHandle: int, context: dict[str, str] | None = None) -> Awaitable[int]:
        return AnalyzerRemoteControl._op_GetOverviewItemChildCount.invokeAsync(self, ((itemHandle, ), context))

    def GetOverviewItemChild(self, itemHandle: int, childIndex: int, context: dict[str, str] | None = None) -> int:
        return AnalyzerRemoteControl._op_GetOverviewItemChild.invoke(self, ((itemHandle, childIndex), context))

    def GetOverviewItemChildAsync(self, itemHandle: int, childIndex: int, context: dict[str, str] | None = None) -> Awaitable[int]:
        return AnalyzerRemoteControl._op_GetOverviewItemChild.invokeAsync(self, ((itemHandle, childIndex), context))

    def GetOverviewItemChildren(self, itemHandle: int, childIndex: int, childCount: int, context: dict[str, str] | None = None) -> list[int]:
        return AnalyzerRemoteControl._op_GetOverviewItemChildren.invoke(self, ((itemHandle, childIndex, childCount), context))

    def GetOverviewItemChildrenAsync(self, itemHandle: int, childIndex: int, childCount: int, context: dict[str, str] | None = None) -> Awaitable[list[int]]:
        return AnalyzerRemoteControl._op_GetOverviewItemChildren.invokeAsync(self, ((itemHandle, childIndex, childCount), context))

    def SearchOverviewItems(self, itemHandle: int, childIndex: int, childCount: int, maxDepth: int, descriptionFilters: Sequence[str], fieldNameFilters: Sequence[str], fieldValueFilters: Sequence[str], context: dict[str, str] | None = None) -> list[int]:
        return AnalyzerRemoteControl._op_SearchOverviewItems.invoke(self, ((itemHandle, childIndex, childCount, maxDepth, descriptionFilters, fieldNameFilters, fieldValueFilters), context))

    def SearchOverviewItemsAsync(self, itemHandle: int, childIndex: int, childCount: int, maxDepth: int, descriptionFilters: Sequence[str], fieldNameFilters: Sequence[str], fieldValueFilters: Sequence[str], context: dict[str, str] | None = None) -> Awaitable[list[int]]:
        return AnalyzerRemoteControl._op_SearchOverviewItems.invokeAsync(self, ((itemHandle, childIndex, childCount, maxDepth, descriptionFilters, fieldNameFilters, fieldValueFilters), context))

    def ReleaseAllOverviewItemHandles(self, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_ReleaseAllOverviewItemHandles.invoke(self, ((), context))

    def ReleaseAllOverviewItemHandlesAsync(self, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_ReleaseAllOverviewItemHandles.invokeAsync(self, ((), context))

    def SelectOverviewItem(self, itemHandle: int, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_SelectOverviewItem.invoke(self, ((itemHandle, ), context))

    def SelectOverviewItemAsync(self, itemHandle: int, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_SelectOverviewItem.invokeAsync(self, ((itemHandle, ), context))

    def GetSelectedOverviewItem(self, context: dict[str, str] | None = None) -> int:
        return AnalyzerRemoteControl._op_GetSelectedOverviewItem.invoke(self, ((), context))

    def GetSelectedOverviewItemAsync(self, context: dict[str, str] | None = None) -> Awaitable[int]:
        return AnalyzerRemoteControl._op_GetSelectedOverviewItem.invokeAsync(self, ((), context))

    def GetLogicSignalsState(self, timeInPicoseconds: int, context: dict[str, str] | None = None) -> int:
        return AnalyzerRemoteControl._op_GetLogicSignalsState.invoke(self, ((timeInPicoseconds, ), context))

    def GetLogicSignalsStateAsync(self, timeInPicoseconds: int, context: dict[str, str] | None = None) -> Awaitable[int]:
        return AnalyzerRemoteControl._op_GetLogicSignalsState.invokeAsync(self, ((timeInPicoseconds, ), context))

    def FindLogicSignalsTransition(self, fromTimeInPicoseconds: int, toTimeInPicoseconds: int, signalsMask: int, transitionType: LogicSignalTransitionType, context: dict[str, str] | None = None) -> tuple[int, int]:
        return AnalyzerRemoteControl._op_FindLogicSignalsTransition.invoke(self, ((fromTimeInPicoseconds, toTimeInPicoseconds, signalsMask, transitionType), context))

    def FindLogicSignalsTransitionAsync(self, fromTimeInPicoseconds: int, toTimeInPicoseconds: int, signalsMask: int, transitionType: LogicSignalTransitionType, context: dict[str, str] | None = None) -> Awaitable[tuple[int, int]]:
        return AnalyzerRemoteControl._op_FindLogicSignalsTransition.invokeAsync(self, ((fromTimeInPicoseconds, toTimeInPicoseconds, signalsMask, transitionType), context))

    def GetRunningTasks(self, context: dict[str, str] | None = None) -> list[RunningTask]:
        return AnalyzerRemoteControl._op_GetRunningTasks.invoke(self, ((), context))

    def GetRunningTasksAsync(self, context: dict[str, str] | None = None) -> Awaitable[list[RunningTask]]:
        return AnalyzerRemoteControl._op_GetRunningTasks.invokeAsync(self, ((), context))

    def AbortRunningTask(self, name: str, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_AbortRunningTask.invoke(self, ((name, ), context))

    def AbortRunningTaskAsync(self, name: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_AbortRunningTask.invokeAsync(self, ((name, ), context))

    def GetSettings(self, context: dict[str, str] | None = None) -> bytes:
        return AnalyzerRemoteControl._op_GetSettings.invoke(self, ((), context))

    def GetSettingsAsync(self, context: dict[str, str] | None = None) -> Awaitable[bytes]:
        return AnalyzerRemoteControl._op_GetSettings.invokeAsync(self, ((), context))

    def ConfigureSettings(self, settings: Sequence[int] | bytes | Buffer, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_ConfigureSettings.invoke(self, ((settings, ), context))

    def ConfigureSettingsAsync(self, settings: Sequence[int] | bytes | Buffer, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_ConfigureSettings.invokeAsync(self, ((settings, ), context))

    def CancelUserInteraction(self, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_CancelUserInteraction.invoke(self, ((), context))

    def CancelUserInteractionAsync(self, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_CancelUserInteraction.invokeAsync(self, ((), context))

    def InsertComment(self, comment: str, overviewName: str, context: dict[str, str] | None = None) -> None:
        return AnalyzerRemoteControl._op_InsertComment.invoke(self, ((comment, overviewName), context))

    def InsertCommentAsync(self, comment: str, overviewName: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return AnalyzerRemoteControl._op_InsertComment.invokeAsync(self, ((comment, overviewName), context))

    @staticmethod
    def checkedCast(
        proxy: ObjectPrx | None,
        facet: str | None = None,
        context: dict[str, str] | None = None
    ) -> AnalyzerRemoteControlPrx | None:
        return checkedCast(AnalyzerRemoteControlPrx, proxy, facet, context)

    @staticmethod
    def checkedCastAsync(
        proxy: ObjectPrx | None,
        facet: str | None = None,
        context: dict[str, str] | None = None
    ) -> Awaitable[AnalyzerRemoteControlPrx | None ]:
        return checkedCastAsync(AnalyzerRemoteControlPrx, proxy, facet, context)

    @overload
    @staticmethod
    def uncheckedCast(proxy: ObjectPrx, facet: str | None = None) -> AnalyzerRemoteControlPrx:
        ...

    @overload
    @staticmethod
    def uncheckedCast(proxy: None, facet: str | None = None) -> None:
        ...

    @staticmethod
    def uncheckedCast(proxy: ObjectPrx | None, facet: str | None = None) -> AnalyzerRemoteControlPrx | None:
        return uncheckedCast(AnalyzerRemoteControlPrx, proxy, facet)

    @staticmethod
    def ice_staticId() -> str:
        return "::Ellisys::Platform::NetworkRemoteControl::Analyzer::AnalyzerRemoteControl"

IcePy.defineProxy("::Ellisys::Platform::NetworkRemoteControl::Analyzer::AnalyzerRemoteControl", AnalyzerRemoteControlPrx)

class AnalyzerRemoteControl(Object, ABC):
    """
    Notes
    -----
        The Slice compiler generated this skeleton class from Slice interface ``::Ellisys::Platform::NetworkRemoteControl::Analyzer::AnalyzerRemoteControl``.
    """

    _ice_ids: Sequence[str] = ("::Ellisys::Platform::NetworkRemoteControl::Analyzer::AnalyzerRemoteControl", "::Ice::Object", )
    _op_GetAppInfo: IcePy.Operation
    _op_ExitApp: IcePy.Operation
    _op_GetAvailableDataSources: IcePy.Operation
    _op_SelectDataSource: IcePy.Operation
    _op_GetSelectedDataSource: IcePy.Operation
    _op_IsRecording: IcePy.Operation
    _op_GetRecordingStatus: IcePy.Operation
    _op_StartRecording: IcePy.Operation
    _op_StopRecordingAndSaveTraceFile: IcePy.Operation
    _op_AbortRecordingAndDiscardTraceFile: IcePy.Operation
    _op_GetRecordingOptions: IcePy.Operation
    _op_ConfigureRecordingOptions: IcePy.Operation
    _op_InsertMessage: IcePy.Operation
    _op_IsLoading: IcePy.Operation
    _op_StartLoading: IcePy.Operation
    _op_GetTraceFileInfo: IcePy.Operation
    _op_CloseTraceFile: IcePy.Operation
    _op_IsModified: IcePy.Operation
    _op_SaveChanges: IcePy.Operation
    _op_AddMarkerOnSelectedOverviewItem: IcePy.Operation
    _op_AddMarkerAtTime: IcePy.Operation
    _op_GetMarkers: IcePy.Operation
    _op_Export: IcePy.Operation
    _op_GetAvailableOverviews: IcePy.Operation
    _op_GetSelectedOverview: IcePy.Operation
    _op_SelectOverview: IcePy.Operation
    _op_GetAvailableProtocolLayers: IcePy.Operation
    _op_GetSelectedProtocolLayer: IcePy.Operation
    _op_SelectProtocolLayer: IcePy.Operation
    _op_GetOverviewQuery: IcePy.Operation
    _op_SetOverviewQuery: IcePy.Operation
    _op_OverviewRootItem: IcePy.Operation
    _op_GetOverviewItemDescription: IcePy.Operation
    _op_GetOverviewItemsDescription: IcePy.Operation
    _op_GetOverviewItemTimeInPicoseconds: IcePy.Operation
    _op_GetOverviewItemsTimeInPicoseconds: IcePy.Operation
    _op_GetOverviewItemData: IcePy.Operation
    _op_GetOverviewItemsData: IcePy.Operation
    _op_GetOverviewItemXmlReport: IcePy.Operation
    _op_GetOverviewItemsXmlReport: IcePy.Operation
    _op_GetOverviewItemXmlReportFiltered: IcePy.Operation
    _op_GetOverviewItemsXmlReportFiltered: IcePy.Operation
    _op_GetOverviewItemChildCount: IcePy.Operation
    _op_GetOverviewItemChild: IcePy.Operation
    _op_GetOverviewItemChildren: IcePy.Operation
    _op_SearchOverviewItems: IcePy.Operation
    _op_ReleaseAllOverviewItemHandles: IcePy.Operation
    _op_SelectOverviewItem: IcePy.Operation
    _op_GetSelectedOverviewItem: IcePy.Operation
    _op_GetLogicSignalsState: IcePy.Operation
    _op_FindLogicSignalsTransition: IcePy.Operation
    _op_GetRunningTasks: IcePy.Operation
    _op_AbortRunningTask: IcePy.Operation
    _op_GetSettings: IcePy.Operation
    _op_ConfigureSettings: IcePy.Operation
    _op_CancelUserInteraction: IcePy.Operation
    _op_InsertComment: IcePy.Operation

    @staticmethod
    def ice_staticId() -> str:
        return "::Ellisys::Platform::NetworkRemoteControl::Analyzer::AnalyzerRemoteControl"

    @abstractmethod
    def GetAppInfo(self, current: Current) -> AppInfo | Awaitable[AppInfo]:
        pass

    @abstractmethod
    def ExitApp(self, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetAvailableDataSources(self, current: Current) -> Sequence[str] | Awaitable[Sequence[str]]:
        pass

    @abstractmethod
    def SelectDataSource(self, dataSourceUniqueId: str, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetSelectedDataSource(self, current: Current) -> str | Awaitable[str]:
        pass

    @abstractmethod
    def IsRecording(self, current: Current) -> bool | Awaitable[bool]:
        pass

    @abstractmethod
    def GetRecordingStatus(self, current: Current) -> RecordingStatus | Awaitable[RecordingStatus]:
        pass

    @abstractmethod
    def StartRecording(self, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def StopRecordingAndSaveTraceFile(self, filename: str, overwrite: bool, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def AbortRecordingAndDiscardTraceFile(self, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetRecordingOptions(self, relevantOnly: bool, current: Current) -> str | Awaitable[str]:
        pass

    @abstractmethod
    def ConfigureRecordingOptions(self, options: str, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def InsertMessage(self, severity: MessageSeverity, message: str, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def IsLoading(self, current: Current) -> bool | Awaitable[bool]:
        pass

    @abstractmethod
    def StartLoading(self, filename: str, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetTraceFileInfo(self, current: Current) -> TraceFileInfo | Awaitable[TraceFileInfo]:
        pass

    @abstractmethod
    def CloseTraceFile(self, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def IsModified(self, current: Current) -> bool | Awaitable[bool]:
        pass

    @abstractmethod
    def SaveChanges(self, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def AddMarkerOnSelectedOverviewItem(self, marker: AddMarker, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def AddMarkerAtTime(self, timeInPicoseconds: int, marker: AddMarker, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetMarkers(self, current: Current) -> Sequence[GetMarker] | Awaitable[Sequence[GetMarker]]:
        pass

    @abstractmethod
    def Export(self, outputFilename: str, exportName: str, exportOptions: list[ExportOption], current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetAvailableOverviews(self, current: Current) -> Sequence[str] | Awaitable[Sequence[str]]:
        pass

    @abstractmethod
    def GetSelectedOverview(self, current: Current) -> str | Awaitable[str]:
        pass

    @abstractmethod
    def SelectOverview(self, overviewName: str, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetAvailableProtocolLayers(self, current: Current) -> Sequence[str] | Awaitable[Sequence[str]]:
        pass

    @abstractmethod
    def GetSelectedProtocolLayer(self, current: Current) -> str | Awaitable[str]:
        pass

    @abstractmethod
    def SelectProtocolLayer(self, protocolLayerName: str, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetOverviewQuery(self, current: Current) -> str | Awaitable[str]:
        pass

    @abstractmethod
    def SetOverviewQuery(self, query: str, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def OverviewRootItem(self, current: Current) -> int | Awaitable[int]:
        pass

    @abstractmethod
    def GetOverviewItemDescription(self, itemHandle: int, current: Current) -> str | Awaitable[str]:
        pass

    @abstractmethod
    def GetOverviewItemsDescription(self, itemHandles: list[int], current: Current) -> Sequence[str] | Awaitable[Sequence[str]]:
        pass

    @abstractmethod
    def GetOverviewItemTimeInPicoseconds(self, itemHandle: int, current: Current) -> int | Awaitable[int]:
        pass

    @abstractmethod
    def GetOverviewItemsTimeInPicoseconds(self, itemHandles: list[int], current: Current) -> Sequence[int] | Buffer | Awaitable[Sequence[int] | Buffer]:
        pass

    @abstractmethod
    def GetOverviewItemData(self, itemHandle: int, current: Current) -> Sequence[int] | bytes | Buffer | Awaitable[Sequence[int] | bytes | Buffer]:
        pass

    @abstractmethod
    def GetOverviewItemsData(self, itemHandles: list[int], current: Current) -> Sequence[Sequence[int] | bytes | Buffer] | Awaitable[Sequence[Sequence[int] | bytes | Buffer]]:
        pass

    @abstractmethod
    def GetOverviewItemXmlReport(self, itemHandle: int, current: Current) -> str | Awaitable[str]:
        pass

    @abstractmethod
    def GetOverviewItemsXmlReport(self, itemHandles: list[int], current: Current) -> Sequence[str] | Awaitable[Sequence[str]]:
        pass

    @abstractmethod
    def GetOverviewItemXmlReportFiltered(self, itemHandle: int, fieldNameFilters: list[str], current: Current) -> str | Awaitable[str]:
        pass

    @abstractmethod
    def GetOverviewItemsXmlReportFiltered(self, itemHandles: list[int], fieldNameFilters: list[str], current: Current) -> Sequence[str] | Awaitable[Sequence[str]]:
        pass

    @abstractmethod
    def GetOverviewItemChildCount(self, itemHandle: int, current: Current) -> int | Awaitable[int]:
        pass

    @abstractmethod
    def GetOverviewItemChild(self, itemHandle: int, childIndex: int, current: Current) -> int | Awaitable[int]:
        pass

    @abstractmethod
    def GetOverviewItemChildren(self, itemHandle: int, childIndex: int, childCount: int, current: Current) -> Sequence[int] | Buffer | Awaitable[Sequence[int] | Buffer]:
        pass

    @abstractmethod
    def SearchOverviewItems(self, itemHandle: int, childIndex: int, childCount: int, maxDepth: int, descriptionFilters: list[str], fieldNameFilters: list[str], fieldValueFilters: list[str], current: Current) -> Sequence[int] | Buffer | Awaitable[Sequence[int] | Buffer]:
        pass

    @abstractmethod
    def ReleaseAllOverviewItemHandles(self, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def SelectOverviewItem(self, itemHandle: int, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetSelectedOverviewItem(self, current: Current) -> int | Awaitable[int]:
        pass

    @abstractmethod
    def GetLogicSignalsState(self, timeInPicoseconds: int, current: Current) -> int | Awaitable[int]:
        pass

    @abstractmethod
    def FindLogicSignalsTransition(self, fromTimeInPicoseconds: int, toTimeInPicoseconds: int, signalsMask: int, transitionType: LogicSignalTransitionType, current: Current) -> tuple[int, int] | Awaitable[tuple[int, int]]:
        pass

    @abstractmethod
    def GetRunningTasks(self, current: Current) -> Sequence[RunningTask] | Awaitable[Sequence[RunningTask]]:
        pass

    @abstractmethod
    def AbortRunningTask(self, name: str, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetSettings(self, current: Current) -> Sequence[int] | bytes | Buffer | Awaitable[Sequence[int] | bytes | Buffer]:
        pass

    @abstractmethod
    def ConfigureSettings(self, settings: bytes, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def CancelUserInteraction(self, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def InsertComment(self, comment: str, overviewName: str, current: Current) -> None | Awaitable[None]:
        pass

AnalyzerRemoteControl._op_GetAppInfo = IcePy.Operation(
    "GetAppInfo",
    "GetAppInfo",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_AppInfo_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_ExitApp = IcePy.Operation(
    "ExitApp",
    "ExitApp",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetAvailableDataSources = IcePy.Operation(
    "GetAvailableDataSources",
    "GetAvailableDataSources",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_SelectDataSource = IcePy.Operation(
    "SelectDataSource",
    "SelectDataSource",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetSelectedDataSource = IcePy.Operation(
    "GetSelectedDataSource",
    "GetSelectedDataSource",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), IcePy._t_string, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_IsRecording = IcePy.Operation(
    "IsRecording",
    "IsRecording",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), IcePy._t_bool, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetRecordingStatus = IcePy.Operation(
    "GetRecordingStatus",
    "GetRecordingStatus",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_RecordingStatus_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_StartRecording = IcePy.Operation(
    "StartRecording",
    "StartRecording",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_StopRecordingAndSaveTraceFile = IcePy.Operation(
    "StopRecordingAndSaveTraceFile",
    "StopRecordingAndSaveTraceFile",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0), ((), IcePy._t_bool, False, 0)),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_AbortRecordingAndDiscardTraceFile = IcePy.Operation(
    "AbortRecordingAndDiscardTraceFile",
    "AbortRecordingAndDiscardTraceFile",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetRecordingOptions = IcePy.Operation(
    "GetRecordingOptions",
    "GetRecordingOptions",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_bool, False, 0),),
    (),
    ((), IcePy._t_string, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_ConfigureRecordingOptions = IcePy.Operation(
    "ConfigureRecordingOptions",
    "ConfigureRecordingOptions",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_InsertMessage = IcePy.Operation(
    "InsertMessage",
    "InsertMessage",
    OperationMode.Normal,
    None,
    (),
    (((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_MessageSeverity_t, False, 0), ((), IcePy._t_string, False, 0)),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_IsLoading = IcePy.Operation(
    "IsLoading",
    "IsLoading",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), IcePy._t_bool, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_StartLoading = IcePy.Operation(
    "StartLoading",
    "StartLoading",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetTraceFileInfo = IcePy.Operation(
    "GetTraceFileInfo",
    "GetTraceFileInfo",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_TraceFileInfo_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_CloseTraceFile = IcePy.Operation(
    "CloseTraceFile",
    "CloseTraceFile",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_IsModified = IcePy.Operation(
    "IsModified",
    "IsModified",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), IcePy._t_bool, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_SaveChanges = IcePy.Operation(
    "SaveChanges",
    "SaveChanges",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_AddMarkerOnSelectedOverviewItem = IcePy.Operation(
    "AddMarkerOnSelectedOverviewItem",
    "AddMarkerOnSelectedOverviewItem",
    OperationMode.Normal,
    None,
    (),
    (((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_AddMarker_t, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_AddMarkerAtTime = IcePy.Operation(
    "AddMarkerAtTime",
    "AddMarkerAtTime",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_long, False, 0), ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_AddMarker_t, False, 0)),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetMarkers = IcePy.Operation(
    "GetMarkers",
    "GetMarkers",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_GetMarkerArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_Export = IcePy.Operation(
    "Export",
    "Export",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0), ((), IcePy._t_string, False, 0), ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_ExportOptionArray_t, False, 0)),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetAvailableOverviews = IcePy.Operation(
    "GetAvailableOverviews",
    "GetAvailableOverviews",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetSelectedOverview = IcePy.Operation(
    "GetSelectedOverview",
    "GetSelectedOverview",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), IcePy._t_string, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_SelectOverview = IcePy.Operation(
    "SelectOverview",
    "SelectOverview",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetAvailableProtocolLayers = IcePy.Operation(
    "GetAvailableProtocolLayers",
    "GetAvailableProtocolLayers",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetSelectedProtocolLayer = IcePy.Operation(
    "GetSelectedProtocolLayer",
    "GetSelectedProtocolLayer",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), IcePy._t_string, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_SelectProtocolLayer = IcePy.Operation(
    "SelectProtocolLayer",
    "SelectProtocolLayer",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewQuery = IcePy.Operation(
    "GetOverviewQuery",
    "GetOverviewQuery",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), IcePy._t_string, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_SetOverviewQuery = IcePy.Operation(
    "SetOverviewQuery",
    "SetOverviewQuery",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_OverviewRootItem = IcePy.Operation(
    "OverviewRootItem",
    "OverviewRootItem",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), IcePy._t_int, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemDescription = IcePy.Operation(
    "GetOverviewItemDescription",
    "GetOverviewItemDescription",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_int, False, 0),),
    (),
    ((), IcePy._t_string, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemsDescription = IcePy.Operation(
    "GetOverviewItemsDescription",
    "GetOverviewItemsDescription",
    OperationMode.Normal,
    None,
    (),
    (((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_HandleArray_t, False, 0),),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemTimeInPicoseconds = IcePy.Operation(
    "GetOverviewItemTimeInPicoseconds",
    "GetOverviewItemTimeInPicoseconds",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_int, False, 0),),
    (),
    ((), IcePy._t_long, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemsTimeInPicoseconds = IcePy.Operation(
    "GetOverviewItemsTimeInPicoseconds",
    "GetOverviewItemsTimeInPicoseconds",
    OperationMode.Normal,
    None,
    (),
    (((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_HandleArray_t, False, 0),),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_TimeArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemData = IcePy.Operation(
    "GetOverviewItemData",
    "GetOverviewItemData",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_int, False, 0),),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_ByteArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemsData = IcePy.Operation(
    "GetOverviewItemsData",
    "GetOverviewItemsData",
    OperationMode.Normal,
    None,
    (),
    (((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_HandleArray_t, False, 0),),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_ByteArrays_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemXmlReport = IcePy.Operation(
    "GetOverviewItemXmlReport",
    "GetOverviewItemXmlReport",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_int, False, 0),),
    (),
    ((), IcePy._t_string, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemsXmlReport = IcePy.Operation(
    "GetOverviewItemsXmlReport",
    "GetOverviewItemsXmlReport",
    OperationMode.Normal,
    None,
    (),
    (((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_HandleArray_t, False, 0),),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemXmlReportFiltered = IcePy.Operation(
    "GetOverviewItemXmlReportFiltered",
    "GetOverviewItemXmlReportFiltered",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_int, False, 0), ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0)),
    (),
    ((), IcePy._t_string, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemsXmlReportFiltered = IcePy.Operation(
    "GetOverviewItemsXmlReportFiltered",
    "GetOverviewItemsXmlReportFiltered",
    OperationMode.Normal,
    None,
    (),
    (((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_HandleArray_t, False, 0), ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0)),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemChildCount = IcePy.Operation(
    "GetOverviewItemChildCount",
    "GetOverviewItemChildCount",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_int, False, 0),),
    (),
    ((), IcePy._t_int, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemChild = IcePy.Operation(
    "GetOverviewItemChild",
    "GetOverviewItemChild",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_int, False, 0), ((), IcePy._t_int, False, 0)),
    (),
    ((), IcePy._t_int, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetOverviewItemChildren = IcePy.Operation(
    "GetOverviewItemChildren",
    "GetOverviewItemChildren",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_int, False, 0), ((), IcePy._t_int, False, 0), ((), IcePy._t_int, False, 0)),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_HandleArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_SearchOverviewItems = IcePy.Operation(
    "SearchOverviewItems",
    "SearchOverviewItems",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_int, False, 0), ((), IcePy._t_int, False, 0), ((), IcePy._t_int, False, 0), ((), IcePy._t_int, False, 0), ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0), ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0), ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t, False, 0)),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_HandleArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_ReleaseAllOverviewItemHandles = IcePy.Operation(
    "ReleaseAllOverviewItemHandles",
    "ReleaseAllOverviewItemHandles",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_SelectOverviewItem = IcePy.Operation(
    "SelectOverviewItem",
    "SelectOverviewItem",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_int, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetSelectedOverviewItem = IcePy.Operation(
    "GetSelectedOverviewItem",
    "GetSelectedOverviewItem",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), IcePy._t_int, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetLogicSignalsState = IcePy.Operation(
    "GetLogicSignalsState",
    "GetLogicSignalsState",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_long, False, 0),),
    (((), IcePy._t_int, False, 0),),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_FindLogicSignalsTransition = IcePy.Operation(
    "FindLogicSignalsTransition",
    "FindLogicSignalsTransition",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_long, False, 0), ((), IcePy._t_long, False, 0), ((), IcePy._t_int, False, 0), ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_LogicSignalTransitionType_t, False, 0)),
    (((), IcePy._t_int, False, 0), ((), IcePy._t_long, False, 0)),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetRunningTasks = IcePy.Operation(
    "GetRunningTasks",
    "GetRunningTasks",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_RunningTaskArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_AbortRunningTask = IcePy.Operation(
    "AbortRunningTask",
    "AbortRunningTask",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_GetSettings = IcePy.Operation(
    "GetSettings",
    "GetSettings",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_ByteArray_t, False, 0),
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_ConfigureSettings = IcePy.Operation(
    "ConfigureSettings",
    "ConfigureSettings",
    OperationMode.Normal,
    None,
    (),
    (((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_ByteArray_t, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_CancelUserInteraction = IcePy.Operation(
    "CancelUserInteraction",
    "CancelUserInteraction",
    OperationMode.Normal,
    None,
    (),
    (),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

AnalyzerRemoteControl._op_InsertComment = IcePy.Operation(
    "InsertComment",
    "InsertComment",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0), ((), IcePy._t_string, False, 0)),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

__all__ = ["AnalyzerRemoteControl", "AnalyzerRemoteControlPrx", "_Ellisys_Platform_NetworkRemoteControl_Analyzer_AnalyzerRemoteControlPrx_t"]
