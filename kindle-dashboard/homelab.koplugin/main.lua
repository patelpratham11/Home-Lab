-- Homelab Dashboard plugin for KOReader
-- Fetches a PNG from the user's local Kindle Dashboard and displays it full-screen.

local WidgetContainer = require("ui/widget/container/widgetcontainer")
local InputContainer = require("ui/widget/container/inputcontainer")
local ImageWidget = require("ui/widget/imagewidget")
local InfoMessage = require("ui/widget/infomessage")
local UIManager = require("ui/uimanager")
local Device = require("device")
local RenderImage = require("ui/renderimage")
local DataStorage = require("datastorage")
local Geom = require("ui/geometry")
local GestureRange = require("ui/gesturerange")
local http = require("socket.http")
local ltn12 = require("ltn12")
local _ = require("gettext")

local Dashboard = WidgetContainer:extend{
    name = "homelab",
    is_doc_only = false,
}

local DASHBOARD_URL = "http://10.0.0.74:8000/dashboard.png"
local REFRESH_SECONDS = 900

function Dashboard:init()
    self.image_path = DataStorage:getDataDir() .. "/homelab-dashboard.png"
    self.temp_path = self.image_path .. ".tmp"
    self.refresh_task = function() self:refreshDashboard() end
    self.ui.menu:registerToMainMenu(self)
end

function Dashboard:addToMainMenu(menu_items)
    menu_items.homelab_dashboard = {
        text = _("Homelab dashboard"),
        sorting_hint = "more_tools",
        callback = function() self:startDashboard() end,
    }
end

function Dashboard:downloadImage()
    local file, err = io.open(self.temp_path, "wb")
    if not file then
        return false, "Cannot create image file: " .. tostring(err)
    end

    http.TIMEOUT = 15
    local _, status = http.request{
        url = DASHBOARD_URL .. "?t=" .. tostring(os.time()),
        sink = ltn12.sink.file(file),
        headers = { ["Cache-Control"] = "no-cache" },
    }

    if tonumber(status) ~= 200 then
        os.remove(self.temp_path)
        return false, "HTTP " .. tostring(status)
    end

    local check = io.open(self.temp_path, "rb")
    if not check then
        os.remove(self.temp_path)
        return false, "Downloaded image could not be opened"
    end
    local signature = check:read(8)
    check:close()

    if signature ~= "\137PNG\r\n\26\n" then
        os.remove(self.temp_path)
        return false, "Server response was not a PNG image"
    end

    os.remove(self.image_path)
    local ok, rename_err = os.rename(self.temp_path, self.image_path)
    if not ok then
        os.remove(self.temp_path)
        return false, "Could not save image: " .. tostring(rename_err)
    end

    return true
end

function Dashboard:showDashboardImage()
    local screen = Device.screen
    local width, height = screen:getWidth(), screen:getHeight()
    local image_bb = RenderImage:renderImageFile(self.image_path, true, width, height)
    if not image_bb then
        return false
    end

    if self.image_widget then
        UIManager:close(self.image_widget)
        self.image_widget = nil
    end

    local image = ImageWidget:new{
        image = image_bb,
        image_disposable = true,
        width = width,
        height = height,
        alpha = true,
    }

    self.image_widget = InputContainer:new{
        dimen = Geom:new{ x = 0, y = 0, w = width, h = height },
        image,
    }

    self.image_widget.onGestureClose = function()
        self:stopDashboard()
        return true
    end

    self.image_widget.onGestureFetch = function()
        self:refreshDashboard()
        return true
    end

    if Device:isTouchDevice() then
        self.image_widget.ges_events = {
            GestureClose = { GestureRange:new{
                ges = "hold",
                range = Geom:new{ x = 0, y = 0, w = width, h = height },
            } },
            GestureFetch = { GestureRange:new{
                ges = "tap",
                range = Geom:new{ x = 0, y = 0, w = width, h = height },
            } },
        }
    end

    UIManager:show(self.image_widget, "full")
    return true
end

function Dashboard:refreshDashboard()
    local ok, err = self:downloadImage()
    if ok then
        local displayed = self:showDashboardImage()
        if not displayed then
            UIManager:show(InfoMessage:new{ text = _("Dashboard downloaded, but KOReader could not render the PNG.") })
        end
    else
        -- Keep the previously displayed/cached image if the network is unavailable.
        if not self.image_widget then
            UIManager:show(InfoMessage:new{ text = _("Dashboard refresh failed: ") .. tostring(err) })
        end
    end

    if self.running then
        UIManager:unschedule(self.refresh_task)
        UIManager:scheduleIn(REFRESH_SECONDS, self.refresh_task)
    end
end

function Dashboard:startDashboard()
    self.running = true
    self:refreshDashboard()
end

function Dashboard:stopDashboard()
    self.running = false
    UIManager:unschedule(self.refresh_task)
    if self.image_widget then
        UIManager:close(self.image_widget)
        self.image_widget = nil
    end
end

function Dashboard:onCloseWidget()
    self:stopDashboard()
end

return Dashboard
