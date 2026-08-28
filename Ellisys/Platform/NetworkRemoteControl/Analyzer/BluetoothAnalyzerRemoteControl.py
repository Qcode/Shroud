# Copyright (c) ZeroC, Inc.

# slice2py version 3.8.1

from __future__ import annotations
import IcePy

from Ellisys.Platform.NetworkRemoteControl.Analyzer.AddMarker import _Ellisys_Platform_NetworkRemoteControl_Analyzer_AddMarker_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.AnalyzerRemoteControl import AnalyzerRemoteControl
from Ellisys.Platform.NetworkRemoteControl.Analyzer.AnalyzerRemoteControl import AnalyzerRemoteControlPrx

from Ellisys.Platform.NetworkRemoteControl.Analyzer.AppInfo import _Ellisys_Platform_NetworkRemoteControl_Analyzer_AppInfo_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.BluetoothAnalyzerRemoteControl_forward import _Ellisys_Platform_NetworkRemoteControl_Analyzer_BluetoothAnalyzerRemoteControlPrx_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.ByteArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_ByteArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.ByteArrays import _Ellisys_Platform_NetworkRemoteControl_Analyzer_ByteArrays_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.ChannelsSummary import _Ellisys_Platform_NetworkRemoteControl_Analyzer_ChannelsSummary_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.DeviceAddressArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_DeviceAddressArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.DeviceFilterMode import _Ellisys_Platform_NetworkRemoteControl_Analyzer_DeviceFilterMode_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.ExportOptionArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_ExportOptionArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.GetMarkerArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_GetMarkerArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.HandleArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_HandleArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.LinkKeyByteArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_LinkKeyByteArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.LogicSignalTransitionType import _Ellisys_Platform_NetworkRemoteControl_Analyzer_LogicSignalTransitionType_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.MessageSeverity import _Ellisys_Platform_NetworkRemoteControl_Analyzer_MessageSeverity_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.OperationFailed import _Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.RecordingStatus import _Ellisys_Platform_NetworkRemoteControl_Analyzer_RecordingStatus_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.RssiArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_RssiArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.RunningTaskArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_RunningTaskArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.StringArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_StringArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.TimeArray import _Ellisys_Platform_NetworkRemoteControl_Analyzer_TimeArray_t

from Ellisys.Platform.NetworkRemoteControl.Analyzer.TraceFileInfo import _Ellisys_Platform_NetworkRemoteControl_Analyzer_TraceFileInfo_t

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
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.ChannelSummary import ChannelSummary
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.DeviceFilterMode import DeviceFilterMode
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.ExportOption import ExportOption
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.GetMarker import GetMarker
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.LogicSignalTransitionType import LogicSignalTransitionType
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.MessageSeverity import MessageSeverity
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.RecordingStatus import RecordingStatus
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.RunningTask import RunningTask
    from Ellisys.Platform.NetworkRemoteControl.Analyzer.TraceFileInfo import TraceFileInfo
    from Ice.Current import Current
    from Ice.ObjectPrx import ObjectPrx
    from collections.abc import Awaitable
    from collections.abc import Buffer
    from collections.abc import Sequence


class BluetoothAnalyzerRemoteControlPrx(AnalyzerRemoteControlPrx):
    """
    Notes
    -----
        The Slice compiler generated this proxy class from Slice interface ``::Ellisys::Platform::NetworkRemoteControl::Analyzer::BluetoothAnalyzerRemoteControl``.
    """

    def SplitTraceFileAndContinueRecording(self, filename: str, context: dict[str, str] | None = None) -> None:
        return BluetoothAnalyzerRemoteControl._op_SplitTraceFileAndContinueRecording.invoke(self, ((filename, ), context))

    def SplitTraceFileAndContinueRecordingAsync(self, filename: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return BluetoothAnalyzerRemoteControl._op_SplitTraceFileAndContinueRecording.invokeAsync(self, ((filename, ), context))

    def AddLinkKey(self, bdaddr1: int, bdaddr2: int, linkKey: Sequence[int] | bytes | Buffer, context: dict[str, str] | None = None) -> None:
        return BluetoothAnalyzerRemoteControl._op_AddLinkKey.invoke(self, ((bdaddr1, bdaddr2, linkKey), context))

    def AddLinkKeyAsync(self, bdaddr1: int, bdaddr2: int, linkKey: Sequence[int] | bytes | Buffer, context: dict[str, str] | None = None) -> Awaitable[None]:
        return BluetoothAnalyzerRemoteControl._op_AddLinkKey.invokeAsync(self, ((bdaddr1, bdaddr2, linkKey), context))

    def ConfigureDeviceFilter(self, mode: DeviceFilterMode, deviceAddrs: Sequence[int] | Buffer, context: dict[str, str] | None = None) -> None:
        return BluetoothAnalyzerRemoteControl._op_ConfigureDeviceFilter.invoke(self, ((mode, deviceAddrs), context))

    def ConfigureDeviceFilterAsync(self, mode: DeviceFilterMode, deviceAddrs: Sequence[int] | Buffer, context: dict[str, str] | None = None) -> Awaitable[None]:
        return BluetoothAnalyzerRemoteControl._op_ConfigureDeviceFilter.invokeAsync(self, ((mode, deviceAddrs), context))

    def GetSpectrumRssi(self, timeInPicoseconds: int, rfChannelNumber: int, context: dict[str, str] | None = None) -> tuple[float, int, int]:
        return BluetoothAnalyzerRemoteControl._op_GetSpectrumRssi.invoke(self, ((timeInPicoseconds, rfChannelNumber), context))

    def GetSpectrumRssiAsync(self, timeInPicoseconds: int, rfChannelNumber: int, context: dict[str, str] | None = None) -> Awaitable[tuple[float, int, int]]:
        return BluetoothAnalyzerRemoteControl._op_GetSpectrumRssi.invokeAsync(self, ((timeInPicoseconds, rfChannelNumber), context))

    def GetSpectrumRssiRange(self, fromTimeInPicoseconds: int, toTimeInPicoseconds: int, rfChannelNumber: int, context: dict[str, str] | None = None) -> tuple[list[float], int, int]:
        return BluetoothAnalyzerRemoteControl._op_GetSpectrumRssiRange.invoke(self, ((fromTimeInPicoseconds, toTimeInPicoseconds, rfChannelNumber), context))

    def GetSpectrumRssiRangeAsync(self, fromTimeInPicoseconds: int, toTimeInPicoseconds: int, rfChannelNumber: int, context: dict[str, str] | None = None) -> Awaitable[tuple[list[float], int, int]]:
        return BluetoothAnalyzerRemoteControl._op_GetSpectrumRssiRange.invokeAsync(self, ((fromTimeInPicoseconds, toTimeInPicoseconds, rfChannelNumber), context))

    def GetChannelsSummary(self, fromTimeInPicoseconds: int, toTimeInPicoseconds: int, context: dict[str, str] | None = None) -> list[ChannelSummary]:
        return BluetoothAnalyzerRemoteControl._op_GetChannelsSummary.invoke(self, ((fromTimeInPicoseconds, toTimeInPicoseconds), context))

    def GetChannelsSummaryAsync(self, fromTimeInPicoseconds: int, toTimeInPicoseconds: int, context: dict[str, str] | None = None) -> Awaitable[list[ChannelSummary]]:
        return BluetoothAnalyzerRemoteControl._op_GetChannelsSummary.invokeAsync(self, ((fromTimeInPicoseconds, toTimeInPicoseconds), context))

    def ExportAudio(self, outputDirectory: str, context: dict[str, str] | None = None) -> None:
        return BluetoothAnalyzerRemoteControl._op_ExportAudio.invoke(self, ((outputDirectory, ), context))

    def ExportAudioAsync(self, outputDirectory: str, context: dict[str, str] | None = None) -> Awaitable[None]:
        return BluetoothAnalyzerRemoteControl._op_ExportAudio.invokeAsync(self, ((outputDirectory, ), context))

    @staticmethod
    def checkedCast(
        proxy: ObjectPrx | None,
        facet: str | None = None,
        context: dict[str, str] | None = None
    ) -> BluetoothAnalyzerRemoteControlPrx | None:
        return checkedCast(BluetoothAnalyzerRemoteControlPrx, proxy, facet, context)

    @staticmethod
    def checkedCastAsync(
        proxy: ObjectPrx | None,
        facet: str | None = None,
        context: dict[str, str] | None = None
    ) -> Awaitable[BluetoothAnalyzerRemoteControlPrx | None ]:
        return checkedCastAsync(BluetoothAnalyzerRemoteControlPrx, proxy, facet, context)

    @overload
    @staticmethod
    def uncheckedCast(proxy: ObjectPrx, facet: str | None = None) -> BluetoothAnalyzerRemoteControlPrx:
        ...

    @overload
    @staticmethod
    def uncheckedCast(proxy: None, facet: str | None = None) -> None:
        ...

    @staticmethod
    def uncheckedCast(proxy: ObjectPrx | None, facet: str | None = None) -> BluetoothAnalyzerRemoteControlPrx | None:
        return uncheckedCast(BluetoothAnalyzerRemoteControlPrx, proxy, facet)

    @staticmethod
    def ice_staticId() -> str:
        return "::Ellisys::Platform::NetworkRemoteControl::Analyzer::BluetoothAnalyzerRemoteControl"

IcePy.defineProxy("::Ellisys::Platform::NetworkRemoteControl::Analyzer::BluetoothAnalyzerRemoteControl", BluetoothAnalyzerRemoteControlPrx)

class BluetoothAnalyzerRemoteControl(AnalyzerRemoteControl, ABC):
    """
    Notes
    -----
        The Slice compiler generated this skeleton class from Slice interface ``::Ellisys::Platform::NetworkRemoteControl::Analyzer::BluetoothAnalyzerRemoteControl``.
    """

    _ice_ids: Sequence[str] = ("::Ellisys::Platform::NetworkRemoteControl::Analyzer::AnalyzerRemoteControl", "::Ellisys::Platform::NetworkRemoteControl::Analyzer::BluetoothAnalyzerRemoteControl", "::Ice::Object", )
    _op_SplitTraceFileAndContinueRecording: IcePy.Operation
    _op_AddLinkKey: IcePy.Operation
    _op_ConfigureDeviceFilter: IcePy.Operation
    _op_GetSpectrumRssi: IcePy.Operation
    _op_GetSpectrumRssiRange: IcePy.Operation
    _op_GetChannelsSummary: IcePy.Operation
    _op_ExportAudio: IcePy.Operation

    @staticmethod
    def ice_staticId() -> str:
        return "::Ellisys::Platform::NetworkRemoteControl::Analyzer::BluetoothAnalyzerRemoteControl"

    @abstractmethod
    def SplitTraceFileAndContinueRecording(self, filename: str, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def AddLinkKey(self, bdaddr1: int, bdaddr2: int, linkKey: bytes, current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def ConfigureDeviceFilter(self, mode: DeviceFilterMode, deviceAddrs: list[int], current: Current) -> None | Awaitable[None]:
        pass

    @abstractmethod
    def GetSpectrumRssi(self, timeInPicoseconds: int, rfChannelNumber: int, current: Current) -> tuple[float, int, int] | Awaitable[tuple[float, int, int]]:
        pass

    @abstractmethod
    def GetSpectrumRssiRange(self, fromTimeInPicoseconds: int, toTimeInPicoseconds: int, rfChannelNumber: int, current: Current) -> tuple[Sequence[float] | Buffer, int, int] | Awaitable[tuple[Sequence[float] | Buffer, int, int]]:
        pass

    @abstractmethod
    def GetChannelsSummary(self, fromTimeInPicoseconds: int, toTimeInPicoseconds: int, current: Current) -> Sequence[ChannelSummary] | Awaitable[Sequence[ChannelSummary]]:
        pass

    @abstractmethod
    def ExportAudio(self, outputDirectory: str, current: Current) -> None | Awaitable[None]:
        pass

BluetoothAnalyzerRemoteControl._op_SplitTraceFileAndContinueRecording = IcePy.Operation(
    "SplitTraceFileAndContinueRecording",
    "SplitTraceFileAndContinueRecording",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0),),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

BluetoothAnalyzerRemoteControl._op_AddLinkKey = IcePy.Operation(
    "AddLinkKey",
    "AddLinkKey",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_long, False, 0), ((), IcePy._t_long, False, 0), ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_LinkKeyByteArray_t, False, 0)),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

BluetoothAnalyzerRemoteControl._op_ConfigureDeviceFilter = IcePy.Operation(
    "ConfigureDeviceFilter",
    "ConfigureDeviceFilter",
    OperationMode.Normal,
    None,
    (),
    (((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_DeviceFilterMode_t, False, 0), ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_DeviceAddressArray_t, False, 0)),
    (),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

BluetoothAnalyzerRemoteControl._op_GetSpectrumRssi = IcePy.Operation(
    "GetSpectrumRssi",
    "GetSpectrumRssi",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_long, False, 0), ((), IcePy._t_int, False, 0)),
    (((), IcePy._t_double, False, 0), ((), IcePy._t_long, False, 0), ((), IcePy._t_long, False, 0)),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

BluetoothAnalyzerRemoteControl._op_GetSpectrumRssiRange = IcePy.Operation(
    "GetSpectrumRssiRange",
    "GetSpectrumRssiRange",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_long, False, 0), ((), IcePy._t_long, False, 0), ((), IcePy._t_int, False, 0)),
    (((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_RssiArray_t, False, 0), ((), IcePy._t_long, False, 0), ((), IcePy._t_long, False, 0)),
    None,
    (_Ellisys_Platform_NetworkRemoteControl_Analyzer_OperationFailed_t,))

BluetoothAnalyzerRemoteControl._op_GetChannelsSummary = IcePy.Operation(
    "GetChannelsSummary",
    "GetChannelsSummary",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_long, False, 0), ((), IcePy._t_long, False, 0)),
    (),
    ((), _Ellisys_Platform_NetworkRemoteControl_Analyzer_ChannelsSummary_t, False, 0),
    ())

BluetoothAnalyzerRemoteControl._op_ExportAudio = IcePy.Operation(
    "ExportAudio",
    "ExportAudio",
    OperationMode.Normal,
    None,
    (),
    (((), IcePy._t_string, False, 0),),
    (),
    None,
    ())

__all__ = ["BluetoothAnalyzerRemoteControl", "BluetoothAnalyzerRemoteControlPrx", "_Ellisys_Platform_NetworkRemoteControl_Analyzer_BluetoothAnalyzerRemoteControlPrx_t"]
